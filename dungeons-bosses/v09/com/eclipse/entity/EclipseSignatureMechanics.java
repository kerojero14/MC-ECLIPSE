package com.eclipse.entity;

import com.eclipse.registry.EclipseRegistries;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import java.util.List;

/** 14 distinct server-authoritative signatures, telegraphed 46 ticks before impact.
 * Normal AI and boss phases remain active; there are always dodge windows.
 * Existing boss IDs and world blocks are never changed by the signature attacks. */
public final class EclipseSignatureMechanics {
    private static final int CHARGE=46;
    private static final String[] NAMES={
        "Totenglocken-Echo","Eidschnitt","Dornengefängnis","Gezeitenbruch",
        "Schlackenschauer","Sternensturz","Sonnenurteil","Eklipsenbruch",
        "Wintergrab","Spiegelbeschwörung","Blitzkette","Leerenwechsel",
        "Scharlachklingentanz","Kettengalgen"
    };
    private EclipseSignatureMechanics() {}

    public static boolean tick(EclipseBoss b, ServerLevel s, LivingEntity target) {
        if (b.signatureTicks==0) {
            if (b.attackCue()!=0 || b.signatureCooldown-->0) return false;
            b.signatureTicks=CHARGE;
            b.signatureCooldown=b.phase()>1?205:275;
            b.signatureAim=target.position();
            b.signatureCycle++;
            b.beginSignature(CHARGE);
            s.playSound(null,b.blockPosition(),SoundEvents.END_PORTAL_FRAME_FILL,
                SoundSource.HOSTILE,1.3f,.65f+b.kind().ordinal()*.022f);
            for(ServerPlayer p:players(s,b,40))
                p.displayClientMessage(Component.literal("§5✦ "+b.kind().displayName+
                    " §d"+NAMES[b.kind().ordinal()]+" §5✦"),true);
            warning(b,s);
            return true;
        }
        b.getNavigation().stop();
        int left=b.signatureTicks;
        if(left%5==0)warning(b,s);
        switch (b.kind()) {
            case BELL_KEEPER -> {
                if(left==26 || left==15 || left==4) bell(b,s,left==26?3:left==15?6:9);
            }
            case VEYRA -> {
                if(left==22 || left==11 || left==2) thorns(b,s,left==22?2.8:left==11?4.4:6.1);
            }
            case ORMOG -> {
                if(left==26 || left==15 || left==4) forge(b,s,left==26?0:left==15?1:2);
            }
            case AURELIA -> {
                if(left==24 || left==14 || left==4) dance(b,s,left==24?3:left==14?5.3:7.7);
            }
            case VARGUN -> {
                if(left==19) chain(b,s);
                if(left==3) finish(b,s);
            }
            default -> { if(left==3)finish(b,s); }
        }
        b.signatureTicks--;
        b.updateSignature(b.signatureTicks);
        return true;
    }
    private static List<ServerPlayer> players(ServerLevel s,EclipseBoss b,double r) {
        return s.getEntitiesOfClass(ServerPlayer.class,b.getBoundingBox().inflate(r,8,r),
            p->p.isAlive()&&!p.isCreative()&&!p.isSpectator());
    }
    private static double dist(Vec3 a,Vec3 b){
        double x=a.x-b.x,z=a.z-b.z;return Math.sqrt(x*x+z*z);
    }
    private static float damage(EclipseBoss b,double m) {
        return (float)Math.min(18,b.kind().damage*m*(b.phase()>1?1.15:1));
    }
    private static boolean hit(EclipseBoss b,ServerPlayer p,double amount) {
        return p.hurt(b.damageSources().mobAttack(b),(float)amount);
    }
    private static DustParticleOptions dust(EclipseBoss b){
        Vector3f v=switch(b.kind()){
            case VEYRA,MORVANE -> new Vector3f(.4f,.95f,.3f);
            case NAERYS,ISKAR -> new Vector3f(.3f,.75f,1);
            case ORMOG,VARGUN -> new Vector3f(1,.4f,.1f);
            case ILYR,VELITH -> new Vector3f(.75f,.45f,1);
            case THAROS -> new Vector3f(.2f,1,1);
            case KAELOR,AURETH,AURELIA -> new Vector3f(1,.18f,.4f);
            default -> new Vector3f(1,.8f,.3f);
        };
        return new DustParticleOptions(v,1.25f);
    }
    private static void ring(EclipseBoss b,ServerLevel s,Vec3 c,double r){
        for(int i=0;i<32;i++){
            double a=2*Math.PI*i/32;
            s.sendParticles(dust(b),c.x+Math.cos(a)*r,c.y+.2,c.z+Math.sin(a)*r,1,0,0,0,0);
        }
    }
    private static void line(EclipseBoss b,ServerLevel s,Vec3 a,Vec3 z){
        Vec3 delta=z.subtract(a).multiply(1,0,1);
        if(delta.lengthSqr()<.01)return;
        Vec3 step=delta.normalize();
        for(double k=0;k<Math.min(22,delta.length());k+=.8) {
            Vec3 p=a.add(step.scale(k));
            s.sendParticles(dust(b),p.x,p.y+.8,p.z,1,0,0,0,0);
        }
    }
    private static void burst(ServerLevel s,Vec3 pos,net.minecraft.core.particles.ParticleOptions particle){
        s.sendParticles(particle,pos.x,pos.y+.7,pos.z,42,2,.6,2,.08);
        s.playSound(null,pos.x,pos.y,pos.z,SoundEvents.GENERIC_EXPLODE,SoundSource.HOSTILE,1f,.78f);
    }
    private static void warning(EclipseBoss b,ServerLevel s){
        Vec3 c=b.position(),m=b.signatureAim;
        switch(b.kind()){
            case BELL_KEEPER -> {ring(b,s,c,3);ring(b,s,c,6);ring(b,s,c,9);}
            case KAELOR,SOLMAREN,THAROS -> line(b,s,c,m);
            case VEYRA,ISKAR -> {ring(b,s,m,3);ring(b,s,m,6);}
            case NAERYS -> ring(b,s,c,9);
            case ORMOG -> {for(int i=0;i<3;i++)ring(b,s,m.add(Math.cos(i*2.1)*4,0,Math.sin(i*2.1)*4),2.5);}
            case ILYR -> {ring(b,s,m,3);for(int i=0;i<4;i++)ring(b,s,m.add(Math.cos(i*Math.PI/2)*6,0,Math.sin(i*Math.PI/2)*6),2);}
            case AURETH -> {
                ring(b,s,c,10);
                for(double x=-9;x<=9;x+=2)for(double z=-9;z<=9;z+=2)
                    if(((b.signatureCycle%2==0)?x+z>1:x+z< -1))
                        s.sendParticles(dust(b),c.x+x,c.y+.3,c.z+z,1,0,0,0,0);
            }
            case VELITH,MORVANE -> ring(b,s,m,4);
            case AURELIA -> {ring(b,s,m,3);ring(b,s,m,5.3);ring(b,s,m,7.7);}
            case VARGUN -> {line(b,s,c,m);ring(b,s,c,5);}
        }
    }
    private static void bell(EclipseBoss b,ServerLevel s,double r){
        ring(b,s,b.position(),r);
        burst(s,b.position(),ParticleTypes.SONIC_BOOM);
        for(ServerPlayer p:players(s,b,12))
            if(Math.abs(dist(p.position(),b.position())-r)<1.5 && hit(b,p,damage(b,.65))) {
                p.addEffect(new MobEffectInstance(MobEffects.CONFUSION,70,0));
                Vec3 d=p.position().subtract(b.position()).multiply(1,0,1);
                if(d.lengthSqr()>.01){Vec3 v=d.normalize().scale(.9);p.push(v.x,.2,v.z);}
            }
    }
    private static void thorns(EclipseBoss b,ServerLevel s,double r){
        Vec3 c=b.signatureAim;ring(b,s,c,r);
        s.sendParticles(ParticleTypes.HAPPY_VILLAGER,c.x,c.y+1,c.z,30,2,1,2,.02);
        for(ServerPlayer p:players(s,b,24))
            if(Math.abs(dist(p.position(),c)-r)<1.5 && hit(b,p,damage(b,.62))) {
                p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,75,2));
                p.addEffect(new MobEffectInstance(MobEffects.POISON,60));
            }
    }
    private static void forge(EclipseBoss b,ServerLevel s,int i){
        double a=i*2*Math.PI/3;
        Vec3 loc=b.signatureAim.add(Math.cos(a)*4,0,Math.sin(a)*4);
        burst(s,loc,ParticleTypes.LAVA);
        for(ServerPlayer p:players(s,b,25))
            if(dist(p.position(),loc)<2.8 && hit(b,p,damage(b,.9)))p.setSecondsOnFire(4);
    }
    private static void dance(EclipseBoss b,ServerLevel s,double r){
        Vec3 c=b.signatureAim;ring(b,s,c,r);
        s.sendParticles(ParticleTypes.CHERRY_LEAVES,c.x,c.y+1,c.z,54,r/2,1,r/2,.05);
        for(ServerPlayer p:players(s,b,26))
            if(Math.abs(dist(p.position(),c)-r)<1.55 && hit(b,p,damage(b,.85))) {
                b.setHealth(Math.min(b.getMaxHealth(),b.getHealth()+2.2f));
                if(b.phase()>1)p.addEffect(new MobEffectInstance(MobEffects.POISON,85));
            }
    }
    private static void chain(EclipseBoss b,ServerLevel s){
        Vec3 c=b.position();
        for(ServerPlayer p:players(s,b,14)) {
            Vec3 d=c.subtract(p.position()).multiply(1,0,1);
            if(d.lengthSqr()>.01 && d.length()<13){
                Vec3 v=d.normalize().scale(.95);
                p.push(v.x,.24,v.z);p.hurtMarked=true;
            }
        }
        s.playSound(null,b.blockPosition(),SoundEvents.CHAIN_BREAK,SoundSource.HOSTILE,1.4f,.68f);
    }
    private static void finish(EclipseBoss b,ServerLevel s){
        Vec3 c=b.position(),m=b.signatureAim;
        switch(b.kind()){
            case KAELOR -> {
                Vec3 to=m.subtract(c).multiply(1,0,1);
                if(to.lengthSqr()>.01){
                    Vec3 dest=c.add(to.normalize().scale(Math.min(to.length(),8)));
                    if(s.noCollision(b,b.getBoundingBox().move(dest.subtract(c))))
                        b.teleportTo(dest.x,dest.y,dest.z);
                }
                burst(s,m,ParticleTypes.SWEEP_ATTACK);
                for(ServerPlayer p:players(s,b,18))
                    if(dist(p.position(),m)<3.2)hit(b,p,damage(b,1.45));
            }
            case NAERYS -> {
                burst(s,c,ParticleTypes.SPLASH);
                for(ServerPlayer p:players(s,b,14)){
                    Vec3 d=p.position().subtract(c).multiply(1,0,1);
                    if(d.lengthSqr()>.01){
                        Vec3 push=d.normalize().scale(1.2);
                        p.push(push.x,.25,push.z);p.hurtMarked=true;
                    }
                    p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,90,1));
                    if(dist(p.position(),c)<9)hit(b,p,damage(b,.55));
                }
            }
            case ILYR -> {
                for(int i=0;i<5;i++){
                    Vec3 loc=i==0?m:m.add(Math.cos(i*Math.PI/2)*6,0,Math.sin(i*Math.PI/2)*6);
                    burst(s,loc,ParticleTypes.END_ROD);
                    for(ServerPlayer p:players(s,b,25))
                        if(dist(p.position(),loc)<2.2 && hit(b,p,damage(b,.8)))
                            p.addEffect(new MobEffectInstance(MobEffects.LEVITATION,30));
                }
            }
            case SOLMAREN -> {
                Vec3 dir=m.subtract(c).multiply(1,0,1);
                if(dir.lengthSqr()<.01)dir=new Vec3(0,0,1);
                dir=dir.normalize();
                burst(s,m,ParticleTypes.FLASH);
                for(ServerPlayer p:players(s,b,22)) {
                    Vec3 q=p.position().subtract(c).multiply(1,0,1);
                    if(Math.abs(q.x*dir.z-q.z*dir.x)<2 && q.dot(dir)>0 && q.dot(dir)<19
                        && hit(b,p,damage(b,1.05)))
                        p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS,50));
                }
            }
            case AURETH -> {
                burst(s,c,ParticleTypes.DRAGON_BREATH);
                for(ServerPlayer p:players(s,b,20)) {
                    Vec3 q=p.position().subtract(c);
                    boolean danger=b.signatureCycle%2==0?q.x+q.z>1:q.x+q.z< -1;
                    if(danger && dist(p.position(),c)<13 && hit(b,p,damage(b,1.08)))
                        p.addEffect(new MobEffectInstance(MobEffects.WITHER,65));
                }
            }
            case ISKAR -> {
                burst(s,m,ParticleTypes.SNOWFLAKE);
                for(ServerPlayer p:players(s,b,22)) {
                    double d=dist(p.position(),m);
                    if(d>3.3 && d<8.5 && hit(b,p,damage(b,.9)))
                        p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,120,2));
                }
            }
            case VELITH -> {
                int existing=s.getEntitiesOfClass(EclipseElite.class,b.getBoundingBox().inflate(20),
                    e->e.isAlive() && e.kind()==EliteKind.MIRROR_SHADE).size();
                int count=Math.min(b.phase()>1?3:2,Math.max(0,3-existing));
                for(int i=0;i<count;i++){
                    EclipseElite e=EclipseRegistries.ELITES.get(EliteKind.MIRROR_SHADE).get().create(s);
                    if(e==null)continue;
                    double a=i*2.4;Vec3 p=m.add(Math.cos(a)*2,0,Math.sin(a)*2);
                    e.moveTo(p.x,p.y,p.z,0,0);
                    if(s.noCollision(e))s.addFreshEntity(e);
                }
                burst(s,m,ParticleTypes.PORTAL);
            }
            case THAROS -> {
                for(ServerPlayer p:players(s,b,21)){
                    LightningBolt bolt=EntityType.LIGHTNING_BOLT.create(s);
                    if(bolt!=null){
                        bolt.moveTo(p.getX(),p.getY(),p.getZ());
                        bolt.setVisualOnly(true);
                        s.addFreshEntity(bolt);
                    }
                    if(dist(p.position(),m)<15 && hit(b,p,damage(b,.75)))
                        p.addEffect(new MobEffectInstance(MobEffects.WEAKNESS,90));
                }
            }
            case MORVANE -> {
                Vec3 back=c.subtract(m).multiply(1,0,1);
                if(back.lengthSqr()<.01)back=new Vec3(1,0,0);
                Vec3 landing=m.add(back.normalize().scale(-3));
                if(s.noCollision(b,b.getBoundingBox().move(landing.subtract(c))))
                    b.teleportTo(landing.x,landing.y,landing.z);
                burst(s,m,ParticleTypes.SCULK_SOUL);
                for(ServerPlayer p:players(s,b,18))
                    if(dist(p.position(),m)<5 && hit(b,p,damage(b,.72)))
                        p.addEffect(new MobEffectInstance(MobEffects.DARKNESS,100));
            }
            case VARGUN -> {
                burst(s,c,ParticleTypes.FLAME);
                for(ServerPlayer p:players(s,b,13))
                    if(dist(p.position(),c)<5.2 && hit(b,p,damage(b,1.6)))
                        p.setSecondsOnFire(4);
            }
            default -> {} // Multi-hit Bell Keeper, Veyra, Ormog, Aurelia already hit in tick().
        }
    }
}
