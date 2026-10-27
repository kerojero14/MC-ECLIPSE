#!/usr/bin/env python3
"""CP6 v1.28: original-am2 Flicker target AI and audiovisual flight states.

Source: EntityFlicker javap -c -p in
ArsMagica2-1.10.2-1.5.1-19.jar.
Original chooses new destination occasionally (1/10 chance on 200-tick
boundary), seeks nearby Lure, otherwise picks water/air/earth/default
altitudes, flees unwarded players inside 5 blocks from age 100, and
vanishes with a particle burst after 10 server ticks. Original
time-of-day cleanup is at 18500..18600. Movement uses ~0.2/tick.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v128_cp6_original_flicker_ai.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/flicker/EclipseFlickerEntity.java"
s=path.read_text(encoding="utf-8")
def patch(a,b):
    global s
    if s.count(a)!=1:raise RuntimeError("CP6 v1.28 Java source drift: "+repr(a[:130]))
    s=s.replace(a,b,1)
patch("import net.minecraft.nbt.CompoundTag;",
"""import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.core.particles.DustParticleOptions;
import org.joml.Vector3f;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.AABB;""")
patch("    private int wanderCooldown;",
"""    private Vec3 targetPosition;
    private int fleeTicks;
    private static final EntityDataAccessor<Boolean> FLEEING=
        SynchedEntityData.defineId(EclipseFlickerEntity.class,EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> FLIGHT_STYLE=
        SynchedEntityData.defineId(EclipseFlickerEntity.class,EntityDataSerializers.INT);
    public boolean isFleeing(){return entityData.get(FLEEING);}
    public int flightStyle(){return entityData.get(FLIGHT_STYLE);}
    public Vec3 getTargetPosition(){return targetPosition;}""")
patch("""        entityData.define(TYPE,"air");""","""        entityData.define(TYPE,"air");
        entityData.define(FLEEING,false);
        entityData.define(FLIGHT_STYLE,0);""")
patch("""        tag.putString("flickerType",getFlickerAffinity());""",
"""        tag.putString("flickerType",getFlickerAffinity());
        tag.putInt("cp6_flee_ticks",fleeTicks);
        if(targetPosition!=null){
            tag.putDouble("cp6_target_x",targetPosition.x);
            tag.putDouble("cp6_target_y",targetPosition.y);
            tag.putDouble("cp6_target_z",targetPosition.z);
        }""")
patch("""        setFlickerAffinity(tag.getString("flickerType"));""",
"""        setFlickerAffinity(tag.getString("flickerType"));
        fleeTicks=Mth.clamp(tag.getInt("cp6_flee_ticks"),0,10);
        entityData.set(FLEEING,fleeTicks>0);
        if(tag.contains("cp6_target_x",Tag.TAG_DOUBLE)
           && tag.contains("cp6_target_y",Tag.TAG_DOUBLE)
           && tag.contains("cp6_target_z",Tag.TAG_DOUBLE)){
            Vec3 value=new Vec3(tag.getDouble("cp6_target_x"),
                tag.getDouble("cp6_target_y"),tag.getDouble("cp6_target_z"));
            // Reject invalid NBT, unrealistic destinations and chunk-load
            // requests. Target will be rebuilt on the next safe AI tick.
            if(Double.isFinite(value.x) && Double.isFinite(value.y)
               && Double.isFinite(value.z) && position().distanceToSqr(value)<=400.0
               && level().hasChunkAt(BlockPos.containing(value)))targetPosition=value;
        }""")
begin="    @Override public void aiStep(){"
end="    @Override protected InteractionResult mobInteract(Player player,InteractionHand hand){"
a=s.find(begin);b=s.find(end,a)
if a<0 or b<0 or s.count(begin)!=1 or s.count(end)!=1:
    raise RuntimeError("CP6 v1.28 expected exactly one old aiStep/mobInteract pair")
replacement=r"""    /** Original model was an ambient flier, not a pathfinding land animal.
     * Server chooses a direction; Vanilla entity movement synchronizes to
     * clients. No world scans may force-load neighboring chunks.
     */
    @Override public void aiStep(){
        super.aiStep();
        setNoGravity(true);
        if(level().isClientSide) return;

        long day=level().getDayTime()%24000L;
        if(day>=18500L && day<=18600L){fadeOut();return;}

        if(tickCount>100 && !isFleeing()){
            for(Player player:level().getEntitiesOfClass(Player.class,
                    getBoundingBox().inflate(5),
                    p->p.isAlive() && !p.isSpectator())){
                if(!hasLureInfusion(player)){
                    entityData.set(FLEEING,true);
                    fleeTicks=0;
                    setDeltaMovement(Vec3.ZERO);
                    break;
                }
            }
        }
        if(isFleeing()){
            if(++fleeTicks>10)fadeOut();
            return;
        }
        if(tickCount%200==0 || targetPosition==null){
            if(random.nextInt(10)==0)chooseDestination();
        }
        if(targetPosition==null){
            // Attempt an initial target without changing original
            // random intervals once one has been chosen.
            if(tickCount%20==0)chooseDestination();
            return;
        }
        Vec3 diff=targetPosition.subtract(position());
        if(diff.lengthSqr()>400 || diff.lengthSqr()<1){
            targetPosition=null;
            setDeltaMovement(getDeltaMovement().scale(.4));
            return;
        }
        Vec3 dir=diff.normalize();
        // Original EntityFlicker uses 0.2 acceleration in normalized direction.
        // Damping reduces oscillation around blocks, keeping server physics
        // within loaded collision shapes.
        Vec3 next=getDeltaMovement().scale(.72).add(dir.scale(.056));
        if(next.lengthSqr()>.04)next=next.normalize().scale(.2);
        if(level().noCollision(this,getBoundingBox().move(next.scale(3)))){
            setDeltaMovement(next);
            entityData.set(FLIGHT_STYLE,dir.y>.2?1:dir.y<-.2?2:0);
            setYRot(-((float)(Mth.atan2(dir.x,dir.z)*180.0/Math.PI)));
            setXRot(Mth.approach(getXRot(),dir.y>0?-70f*(float)dir.y:0f,30f));
        } else {
            targetPosition=null;
            setDeltaMovement(Vec3.ZERO);
        }
        if(tickCount%3==0 && level() instanceof ServerLevel server)
            trail(server,1);
    }
    /** The historical armor check reads AMArmorProperties.armorEffects
     * and permits "fl_lure". Null-safe while supporting older saved gear.
     */
    private static boolean hasLureInfusion(Player player){
        ItemStack chest=player.getItemBySlot(EquipmentSlot.CHEST);
        if(!chest.hasTag())return false;
        CompoundTag root=chest.getTag();
        if(root==null || !root.contains("AMArmorProperties",Tag.TAG_COMPOUND))
            return false;
        return root.getCompound("AMArmorProperties").getString("armorEffects")
                .contains("fl_lure");
    }
    /** Original Flicker is attracted to nearby Flicker Lures, then follows
     * affinity-specific altitudes instead of using one generic wander.
     * Search is bounded to loaded blocks within 5 blocks.
     */
    private void chooseDestination(){
        BlockPos center=blockPosition();
        for(int x=-5;x<=5;x++)for(int y=0;y<=5;y++)for(int z=0;z<=5;z++){
            BlockPos other=center.offset(x,y,z);
            if(!level().hasChunkAt(other))continue;
            if(level().getBlockEntity(other) instanceof
                    com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerLureBlockEntity){
                targetPosition=Vec3.atCenterOf(other).add(
                    random.nextInt(5)-2,1+random.nextInt(3),random.nextInt(5)-2);
                return;
            }
        }
        String affinity=getFlickerAffinity();
        for(int attempts=0;attempts<8;attempts++){
            BlockPos candidate=center.offset(random.nextInt(11)-5,
                    random.nextInt(11)-5,random.nextInt(11)-5);
            if(!level().hasChunkAt(candidate))continue;
            if("water".equals(affinity)){
                // Original prefers submerged points for Water.
                if(!level().getFluidState(candidate).is(
                        net.minecraft.tags.FluidTags.WATER))continue;
            } else {
                int groundY=level().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types
                    .MOTION_BLOCKING_NO_LEAVES,candidate.getX(),candidate.getZ());
                if("air".equals(affinity))
                    candidate=new BlockPos(candidate.getX(),
                        Math.min(level().getMaxBuildHeight()-4,
                            groundY+10+random.nextInt(15)),candidate.getZ());
                else if("earth".equals(affinity))
                    candidate=new BlockPos(candidate.getX(),groundY+1,
                        candidate.getZ());
                else
                    candidate=new BlockPos(candidate.getX(),groundY+3+random.nextInt(5),
                        candidate.getZ());
                if(!level().hasChunkAt(candidate))continue;
                if(!level().getBlockState(candidate).getCollisionShape(level(),candidate)
                    .isEmpty())continue;
            }
            if(position().distanceToSqr(Vec3.atCenterOf(candidate))<=400){
                targetPosition=Vec3.atCenterOf(candidate);return;
            }
        }
        targetPosition=null;
    }
    private void trail(ServerLevel level,int count){
        int rgb=EclipseFlickerAffinity.color(getFlickerAffinity());
        var particle=new DustParticleOptions(new Vector3f(
            ((rgb>>16)&255)/255f,((rgb>>8)&255)/255f,(rgb&255)/255f),.7f);
        level.sendParticles(particle,getX(),getY()+.2,getZ(),
            count,.1,.1,.1,.015);
    }
    private void fadeOut(){
        if(level() instanceof ServerLevel server)trail(server,12);
        discard();
    }
    /** Original flicker() vanishes when struck rather than receiving
     * conventional mob damage.
     */
    @Override public boolean hurt(DamageSource source,float amount){
        if(!level().isClientSide)fadeOut();
        return true;
    }
    @Override public void causeFallDamage(float distance,float multiplier,
                                         DamageSource damageSource){}
    @Override public boolean isPushable(){return false;}
    @Override protected void doPush(net.minecraft.world.entity.Entity other){}
    @Override public boolean canBeLeashed(Player player){return false;}
"""
s=s[:a]+replacement+s[b:]
# Original EntityFlicker: using a filled Jar does not capture a second
# Flicker; instead it performs a magical flick/escape.
old='''        if(!EclipseFlickerJarItem.isEmptyJar(held))return InteractionResult.PASS;'''
new='''        if(EclipseFlickerJarItem.isJar(held)
           && !EclipseFlickerJarItem.isEmptyJar(held)){
            if(!level().isClientSide)fadeOut();
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if(!EclipseFlickerJarItem.isEmptyJar(held))return InteractionResult.PASS;'''
if s.count(old)!=1:raise RuntimeError("v128 original entity Jar interaction changed")
s=s.replace(old,new,1)
path.write_text(s,encoding="utf-8")
aff=path.parent/"EclipseFlickerAffinity.java"
v=aff.read_text(encoding="utf-8")
a="""    public static int index(String affinity) {"""
b="""    /** Original AM2 affinity colors from AMAffinities, shared by
     * particles, renderer and the captured-Jar item tint. */
    public static int color(String affinity) {
        return switch(affinity==null?"":affinity){
            case "air"->0x777777;
            case "arcane"->0xb935cd;
            case "earth"->0x61330b;
            case "ender"->0x3f043d;
            case "fire"->0xef260b;
            case "ice"->0xd3e8fc;
            case "life"->0x34e122;
            case "lightning"->0xdece19;
            case "nature"->0x228718;
            case "water"->0x0b5cef;
            default->0xffffff;
        };
    }
    public static int index(String affinity) {"""
if v.count(a)!=1:raise RuntimeError("CP6 v128 affinity source changed")
aff.write_text(v.replace(a,b,1),encoding="utf-8")
props=root/"gradle.properties"
p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.127")!=1:raise RuntimeError("v128 requires v127")
props.write_text(p.replace("mod_version=1.5.0-restored.127","mod_version=1.5.0-restored.128"),encoding="utf-8")
print("CP6 v128: bounded original affinity-specific flight goals, lure homing, armor-infusion protection, night cleanup, flee effects and synced animation state")
