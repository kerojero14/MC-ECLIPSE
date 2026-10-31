#!/usr/bin/env python3
"""CP4 v0.87: server-authoritative Etherium network hardening.

- Aggregate battery intake capped at 1000 per request across ALL generators.
- A provider capability cannot send power to unloaded or disconnected targets.
- Battery NBT clamps impossible multi-type saves and persists at most 128 links.
- Wrench refuses cross-dimension/old unqualified NBT selections, invalid NBT,
  and explicitly limits links to the original 32-block wrench radius.
- Capabilities revive after a chunk reload (Forge BE lifecycle).
No new mod ID, fake Etherium providers, or client-side power creation.
"""
import json
import sys
from pathlib import Path

if len(sys.argv)!=2:
    raise SystemExit("Usage: v087_cp4_power_integrity.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def replace(path, before, after):
    file=base/path
    old=file.read_text(encoding="utf-8")
    if old.count(before)!=1:
        raise RuntimeError(f"CP4 v0.87 source drift {path}: expected one anchor, found {old.count(before)}: {before[:115]!r}")
    file.write_text(old.replace(before,after,1),encoding="utf-8")

battery="common/block/power/EclipseManaBatteryBlockEntity.java"
replace(battery,
"""    private final LazyOptional<IEtheriumProvider> output=LazyOptional.of(()->power);
    private final LazyOptional<IEtheriumConsumer> input=LazyOptional.of(()->this);""",
"""    private LazyOptional<IEtheriumProvider> output=LazyOptional.of(()->power);
    private LazyOptional<IEtheriumConsumer> input=LazyOptional.of(()->this);""")
replace(battery,
"""            if(world==null||world.isClientSide()||requested<=0||world!=getLevel())return 0;
            EtheriumType selected=dominantType();""",
"""            // Every withdrawal is authorized by server-side range/connectivity,
            // not merely by somebody obtaining a Forge capability handle.
            if(world==null || world.isClientSide() || requested<=0 || world!=getLevel()
                    || target==null || !world.hasChunkAt(target)
                    || !EclipsePowerNodePathfinder.connected(world,worldPosition,target))
                return 0;
            EtheriumType selected=dominantType();""")
replace(battery,
"""        if(source==null||level==null||level.isClientSide()||source.equals(worldPosition)
           || !level.hasChunkAt(source))return;
        var tile=level.getBlockEntity(source);""",
"""        if(source==null||level==null||level.isClientSide()||source.equals(worldPosition)
           || source.distSqr(worldPosition)>32L*32L
           || !level.hasChunkAt(source))return;
        // Removing a saved link always succeeds; adding has a fixed cap.
        if(links.remove(source)){
            setChanged();
            return;
        }
        if(links.size()>=128 || !EclipsePowerNodePathfinder.connected(level,worldPosition,source))
            return;
        var tile=level.getBlockEntity(source);""")
replace(battery,
"""        if(!links.remove(source.immutable()))links.add(source.immutable());
        setChanged();""",
"""        if(links.add(source.immutable()))setChanged();""")
replace(battery,
"""        for(EtheriumType type:EtheriumType.values()){
            int actual=Math.min(available,Math.max(0,tag.getInt(PREFIX+type.name().toLowerCase())));
            balances.put(type,actual);
            available-=actual;
        }""",
"""        // The original Mana Battery holds ONE Etherium family at a time.
        // A corrupt/old save with several positive types must not bypass it:
        // keep the first historical enum type with positive balance only.
        boolean selected=false;
        for(EtheriumType type:EtheriumType.values()){
            int stored=Math.max(0,tag.getInt(PREFIX+type.name().toLowerCase()));
            int actual=!selected ? Math.min(available,stored) : 0;
            if(actual>0)selected=true;
            balances.put(type,actual);
            available-=actual;
        }""")
replace(battery,
"""    @Override public void invalidateCaps(){super.invalidateCaps();output.invalidate();input.invalidate();}
    @NotNull @Override public <T> LazyOptional<T> getCapability(""",
"""    @Override public void invalidateCaps(){
        super.invalidateCaps();
        output.invalidate();
        input.invalidate();
    }
    @Override public void reviveCaps(){
        super.reviveCaps();
        output=LazyOptional.of(()->power);
        input=LazyOptional.of(()->this);
    }
    @NotNull @Override public <T> LazyOptional<T> getCapability(""")

registry="common/block/power/EclipsePowerNodeRegistry.java"
replace(registry,
"""        if(level==null||level.isClientSide()||battery==null||battery.getLevel()!=level)
            return 0;
        var quota=new EnumMap<EtheriumType,Integer>(EtheriumType.class);
        int total=0;""",
"""        if(level==null || level.isClientSide() || battery==null
           || battery.getLevel()!=level || target==null
           || !target.equals(battery.getBlockPos()) || !level.hasChunkAt(target)
           || level.getBlockEntity(target)!=battery)
            return 0;
        int total=0;""")
replace(registry,
"""            if(battery.getTotalStored()>=EclipseManaBatteryBlockEntity.CAPACITY)break;""",
"""            if(battery.getTotalStored()>=EclipseManaBatteryBlockEntity.CAPACITY
               || total>=EclipseManaBatteryBlockEntity.CHARGE_RATE)break;""")
replace(registry,
"""            int available=EclipseManaBatteryBlockEntity.CHARGE_RATE-quota.getOrDefault(type,0);""",
"""            // The original 1000/request rate is PER BATTERY, not per
            // source and not per generator/Etherium family.
            int available=EclipseManaBatteryBlockEntity.CHARGE_RATE-total;""")
replace(registry,
"""            quota.put(type,quota.getOrDefault(type,0)+saved);
            total+=saved;""",
"""            total+=saved;""")
replace(registry,
"""import java.util.EnumMap;
""","")

wrench="common/item/CrystalWrenchItem.java"
replace(wrench,
"""    private static final String SAVED_POS_KEY = ArsMagicaAPI.MOD_ID + ":saved_pos";""",
"""    private static final String SAVED_POS_KEY = ArsMagicaAPI.MOD_ID + ":saved_pos";
    private static final String SAVED_DIM_KEY = ArsMagicaAPI.MOD_ID + ":saved_dimension";""")
replace(wrench,
"""                savePos(context.getItemInHand(), context.getClickedPos());""",
"""                savePos(context.getItemInHand(), context.getClickedPos(),
                        context.getLevel().dimension().location().toString());""")
replace(wrench,
"""            if (savedPos == null) {
                return InteractionResult.PASS;
            }
            if (Math.sqrt(context.getClickedPos().distSqr(savedPos)) > 32) {""",
"""            if (savedPos == null) {
                return InteractionResult.PASS;
            }
            // An old position-only marker must be reselected to prevent
            // binding a generator at identical X/Y/Z in another dimension.
            String savedDimension=context.getItemInHand().getOrCreateTag().getString(SAVED_DIM_KEY);
            if (!context.getLevel().dimension().location().toString().equals(savedDimension)) {
                Player player=context.getPlayer();
                if(player!=null)player.displayClientMessage(
                    Component.translatable("message.arsmagicalegacy.crystal_wrench_dimension")
                             .withStyle(ChatFormatting.RED),true);
                return InteractionResult.FAIL;
            }
            if (!context.getLevel().hasChunkAt(savedPos)
                || !helper.hasEtheriumProvider(context.getLevel(),savedPos)) {
                return InteractionResult.FAIL;
            }
            if (context.getClickedPos().distSqr(savedPos) > 32L*32L) {""")
replace(wrench,
"""    private void savePos(ItemStack stack, BlockPos pos) {
        stack.getOrCreateTag().put(SAVED_POS_KEY, BlockPos.CODEC.encodeStart(NbtOps.INSTANCE, pos).getOrThrow(false, ArsMagicaLegacy.LOGGER::warn));
    }""",
"""    private void savePos(ItemStack stack, BlockPos pos, String dimension) {
        var tag=stack.getOrCreateTag();
        tag.put(SAVED_POS_KEY, BlockPos.CODEC.encodeStart(
            NbtOps.INSTANCE, pos).getOrThrow(false, ArsMagicaLegacy.LOGGER::warn));
        tag.putString(SAVED_DIM_KEY,dimension);
    }""")
replace(wrench,
"""        return BlockPos.CODEC.decode(NbtOps.INSTANCE, stack.getOrCreateTag().get(SAVED_POS_KEY)).map(Pair::getFirst).getOrThrow(false, ArsMagicaLegacy.LOGGER::warn);""",
"""        // Malformed item NBT (including incomplete remote packet data) may
        // not crash the dedicated server on right click.
        return BlockPos.CODEC.decode(NbtOps.INSTANCE,
                stack.getOrCreateTag().get(SAVED_POS_KEY))
                .result().map(Pair::getFirst).orElse(null);""")

assets=root/"src/main/resources/assets/arsmagicalegacy/lang"
for locale,message in (
    ("en_us","Crystal Wrench: select a power node in this dimension again."),
    ("de_de","Kristallschlüssel: Energiequelle in dieser Dimension erneut auswählen."),
):
    file=assets/(locale+".json")
    data=json.loads(file.read_text(encoding="utf-8"))
    key="message.arsmagicalegacy.crystal_wrench_dimension"
    if key in data:raise RuntimeError("Wrench locale exists: "+key)
    data[key]=message
    file.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
properties=root/"gradle.properties"
s=properties.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.86")!=1:
    raise RuntimeError("CP4 integrity v0.87 must be applied after v0.86")
properties.write_text(s.replace("mod_version=1.5.0-restored.86",
                                "mod_version=1.5.0-restored.87"),encoding="utf-8")
print("PASS CP4 v0.87: dimension-safe wrench, loaded-only graph, 32-range/128-links, anti-overdraw battery and single Etherium-type NBT integrity")
