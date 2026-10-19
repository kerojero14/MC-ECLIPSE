#!/usr/bin/env python3
"""Upgrade a checked-out ECLIPSE Dungeons source project to playable v0.8.
Run after the namespace migration, before Gradle compilation.
Idempotence is not required: GitHub Actions extracts the pristine zip each run.
"""
import json, pathlib, re, struct, zlib, sys, shutil

root = pathlib.Path(sys.argv[1]).resolve()
java = root / "src/main/java/com/eclipse"
resources = root / "src/main/resources"
assets = resources / "assets/eclipse_dungeons"
data = resources / "data/eclipse_dungeons"
registry = java / "registry/EclipseRegistries.java"
text = registry.read_text()

def once(old, new, label):
    global text
    if text.count(old) != 1:
        raise RuntimeError("Unable to insert "+label+": expected one occurrence, found "+str(text.count(old)))
    text=text.replace(old,new,1)

once("import com.eclipse.item.EclipseTomeItem;",
"""import com.eclipse.item.EclipseTomeItem;
import com.eclipse.item.BossBladeItem;
import com.eclipse.item.BossRelicItem;
import com.eclipse.item.EclipseArmorItem;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ArmorItem;
import net.minecraftforge.common.ForgeSpawnEggItem;""", "imports")

once("    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, EclipseMod.MODID);",
"""    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, EclipseMod.MODID);
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, EclipseMod.MODID);
    public static final RegistryObject<CreativeModeTab> DUNGEON_TAB =
            TABS.register("dungeons_bosses", () -> CreativeModeTab.builder()
                    .title(Component.literal("ECLIPSE Dungeons & Bosse"))
                    .icon(() -> new ItemStack(net.minecraft.world.item.Items.NETHER_STAR))
                    .displayItems((parameters, output) -> {
                        for (RegistryObject<Item> item : ITEMS.getEntries()) output.accept(item.get());
                    }).build());""","creative tab")
once("    public static final Map<BossKind, RegistryObject<Item>> RELICS = new EnumMap<>(BossKind.class);",
"""    public static final Map<BossKind, RegistryObject<Item>> RELICS = new EnumMap<>(BossKind.class);
    public static final Map<BossKind, RegistryObject<Item>> WEAPONS = new EnumMap<>(BossKind.class);
    public static final Map<BossKind, RegistryObject<Item>> BOSS_EGGS = new EnumMap<>(BossKind.class);
    public static final Map<EliteKind, RegistryObject<Item>> ELITE_EGGS = new EnumMap<>(EliteKind.class);""","registry maps")
once('    public static final RegistryObject<Item> TRIAL_FRAGMENT = ITEMS.register("trial_fragment",',
"""    public static final RegistryObject<Item> RITUAL_EMBER = ITEMS.register("ritual_ember",
            () -> new Item(new Item.Properties().rarity(net.minecraft.world.item.Rarity.UNCOMMON)));
    public static final RegistryObject<Item> ASTRAL_FRAGMENT = ITEMS.register("astral_fragment",
            () -> new Item(new Item.Properties().rarity(net.minecraft.world.item.Rarity.RARE)));
    public static final RegistryObject<Item> DUNGEON_KEY = ITEMS.register("dungeon_key",
            () -> new Item(new Item.Properties().stacksTo(16).rarity(net.minecraft.world.item.Rarity.RARE)));
    public static final RegistryObject<Item> TRIAL_FRAGMENT = ITEMS.register("trial_fragment",""","ritual items")
once("""            ELITE_TROPHIES.put(elite, ITEMS.register(elite.id + "_trophy",""",
"""            ELITE_EGGS.put(elite, ITEMS.register(elite.id + "_spawn_egg",
                    () -> new ForgeSpawnEggItem(ELITES.get(elite),
                            0x223344 + elite.ordinal() * 0x101010,
                            0xDD8844 + elite.ordinal() * 0x050503, new Item.Properties())));
            ELITE_TROPHIES.put(elite, ITEMS.register(elite.id + "_trophy",""","elite eggs")
once("""            RELICS.put(kind, ITEMS.register(kind.id + "_relic", () -> new Item(new Item.Properties().stacksTo(1).fireResistant().rarity(net.minecraft.world.item.Rarity.EPIC))));""",
"""            RELICS.put(kind, ITEMS.register(kind.id + "_relic", () -> new BossRelicItem(kind)));
            WEAPONS.put(kind, ITEMS.register(kind.id + "_blade", () -> new BossBladeItem(kind)));
            BOSS_EGGS.put(kind, ITEMS.register(kind.id + "_spawn_egg",
                    () -> new ForgeSpawnEggItem(BOSSES.get(kind),
                            0x222222 + kind.ordinal() * 0x070707,
                            0xAE5434 + kind.ordinal() * 0x050307, new Item.Properties())));""","boss items and eggs")
once("""        }
    }

    public static void register(IEventBus bus) {""",
"""        }
        for (String family : new String[]{"scarlet","ashchain","starfall"}) {
            for (ArmorItem.Type part : ArmorItem.Type.values()) {
                String piece = switch (part) {
                    case HELMET -> "helmet";
                    case CHESTPLATE -> "chestplate";
                    case LEGGINGS -> "leggings";
                    case BOOTS -> "boots";
                    default -> null;
                };
                if (piece == null) continue;
                ITEMS.register(family + "_" + piece, () -> new EclipseArmorItem(family, part));
            }
        }
    }

    public static void register(IEventBus bus) {""","armor registrations")
once("        ENTITIES.register(bus);\n        bus.addListener", "        ENTITIES.register(bus);\n        TABS.register(bus);\n        bus.addListener","tab registration")
registry.write_text(text)
overlay = pathlib.Path(__file__).parent/"com/eclipse"
for file in overlay.rglob("*.java"):
    target = java / file.relative_to(overlay)
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(file,target)
client = java/"client/EclipseClient.java"
c=client.read_text()
marker="        event.registerLayerDefinition(EclipseBossModel.LAYER, EclipseBossModel::createBodyLayer);"
assert marker in c
client.write_text(c.replace(marker,marker+"\n        event.registerLayerDefinition(EclipseEliteModel.LAYER, EclipseEliteModel::createBodyLayer);"))
renderer=java/"client/EclipseEliteRenderer.java"
rr=renderer.read_text()
needle="new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE))"
assert needle in rr
renderer.write_text(rr.replace(needle,"new EclipseEliteModel(context.bakeLayer(EclipseEliteModel.LAYER))"))

# Crafted dungeon keys have an in-world use: bypass a solved-or-unsolved rune cipher once.
rune_entity=java/"blocks/RuneLockBlockEntity.java"
x=rune_entity.read_text()
anchor="    public boolean solved() { return solved; }"
assert anchor in x
rune_entity.write_text(x.replace(anchor,anchor+"\n    public void unlockWithKey() { solved=true; step=3; setChanged(); }"))
rune_block=java/"blocks/RuneLockBlock.java"
x=rune_block.read_text()
anchor='        if (!player.isShiftKeyDown()) {'
assert anchor in x
x=x.replace(anchor,'''        if (player.getItemInHand(hand).is(EclipseRegistries.DUNGEON_KEY.get())) {
            lock.unlockWithKey();
            if (!player.getAbilities().instabuild) player.getItemInHand(hand).shrink(1);
            server.playSound(null,pos,EclipseRegistries.RUNE_SECRET.get(),SoundSource.BLOCKS,1.0f,0.9f);
            net.minecraft.world.level.block.Block.popResource(server,pos.above(),
                    new ItemStack(EclipseRegistries.ASTRAL_FRAGMENT.get(),1));
            sp.sendSystemMessage(Component.literal("§6Der Dungeonschlüssel hat den Runenverschluss geöffnet!"));
            return InteractionResult.CONSUME;
        }
'''+anchor)
rune_block.write_text(x)

# Pin exactly the platform requested by the user.
gradle = root/"build.gradle"
g=gradle.read_text()
g=re.sub(r"net\.minecraftforge:forge:1\.20\.1-47\.4\.\d+", "net.minecraftforge:forge:1.20.1-47.4.10",g)
g=re.sub(r"version = '0\.7\.[^']+'","version = '0.8.0-alpha'",g)
gradle.write_text(g)
toml=resources/"META-INF/mods.toml"
m=toml.read_text().replace('version="0.7.1-alpha"','version="0.8.0-alpha"')
m=m.replace('versionRange="[47.2.0,)"','versionRange="[47.4.10,)"')
toml.write_text(m)

# All 20 Forge 1.20.1 jigsaw definition JSON files require this field.
structure_files=sorted((data/"worldgen/structure").glob("*.json"))
for path in structure_files:
    obj=json.loads(path.read_text())
    obj["spawn_overrides"]=obj.get("spawn_overrides",{})
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
assert len(structure_files)==20, len(structure_files)

# Generate distinct PNG sprites using standard Python (no Pillow dependency on CI).
def rgba_png(w,h,pixels):
    raw=b"".join(b"\x00"+b"".join(bytes(px) for px in pixels[row*w:(row+1)*w]) for row in range(h))
    def chunk(typ,payload):
        return struct.pack(">I",len(payload))+typ+payload+struct.pack(">I",zlib.crc32(typ+payload)&0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))
        +chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
def pix(path,w,h,fn):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(rgba_png(w,h,[fn(x,y) for y in range(h) for x in range(w)]))

BOSSES = [
 ("bell_keeper","Glockenträger"),("ser_kaelor","Ser Kaelor"),("veyra","Veyra"),
 ("naerys","Naerys"),("ormog","Ormog"),("ilyr","Ilyr"),
 ("solmaren","Solmaren"),("aureth","Aureth"),("iskar","Iskar"),
 ("velith","Velith"),("tharos","Tharos"),("morvane","Morvane"),
 ("aurelia","Aurelia"),("vargun","Vargun")]
ELITES=["thorn_sentinel","drowned_cantor","frost_revenant","mirror_shade","scarlet_warden","ashchain_judge"]
itemmodels=assets/"models/item"
textures=assets/"textures/item"
langpath=assets/"lang/de_de.json"
language=json.loads(langpath.read_text())
english_path=assets/"lang/en_us.json"
english=json.loads(english_path.read_text())

def icon(n,seed,variant):
    palette=[
        (178,137,73),(151,164,190),(73,156,71),(51,172,191),(223,89,36),
        (118,96,222),(230,185,73),(207,55,84),(113,195,234),(170,99,215),
        (78,190,202),(117,157,102),(202,51,100),(209,109,45)]
    base=palette[seed % len(palette)]
    shine=tuple(min(255,int(v*1.35)) for v in base)
    dark=tuple(int(v*0.52) for v in base)
    def color(x,y):
        # Weapon: tapered sword, gold crossguard and hilt, pixel sparks.
        if variant=="blade":
            a=16-y
            if 2<=y<=10 and abs(x-a//2-3)<=1: return (*shine,255)
            if 11<=y<=12 and 3<=x<=12: return (*dark,255)
            if 11<=y<=15 and 7<=x<=8: return (*base,255)
            if (x+y+seed)%43==0: return (*base,255)
        elif variant=="armor":
            if 3<=y<=12 and (abs(x-7)<=4 if 5<=y<=10 else abs(x-7)<=2):
                return (*((shine if (x+y+seed)%4==0 else base) if x%4 else dark),255)
        else:
            if (x-7)**2+(y-7)**2 < 37 and (x+y+seed)%3:
                return (*shine,255) if (x+y)%4==0 else (*base,255)
        return (0,0,0,0)
    return color

def model(name,parent="minecraft:item/generated"):
    (itemmodels/(name+".json")).write_text(json.dumps({"parent":parent,"textures":{"layer0":"eclipse_dungeons:item/"+name}})+"\n")
for n,(bid,display) in enumerate(BOSSES):
    name=bid+"_blade"
    pix(textures/(name+".png"),16,16,icon(name,n,"blade"))
    model(name,"minecraft:item/handheld")
    language["item.eclipse_dungeons."+name]="Klinge von "+display
    english["item.eclipse_dungeons."+name]=display+"'s Blade"
    for egg in [bid+"_spawn_egg"]:
        (itemmodels/(egg+".json")).write_text('{"parent":"minecraft:item/template_spawn_egg"}\n')
        language["item.eclipse_dungeons."+egg]="Beschwörung: "+display
        english["item.eclipse_dungeons."+egg]="Summon "+display
for n,bid in enumerate(ELITES):
    egg=bid+"_spawn_egg"
    (itemmodels/(egg+".json")).write_text('{"parent":"minecraft:item/template_spawn_egg"}\n')
    language["item.eclipse_dungeons."+egg]="Elite: "+language.get("entity.eclipse_dungeons."+bid,bid)
    english["item.eclipse_dungeons."+egg]="Elite Spawn Egg: "+bid.replace("_"," ").title()

for n,name in enumerate(["ritual_ember","astral_fragment","dungeon_key"]):
    pix(textures/(name+".png"),16,16,icon(name,n+4,"relic"))
    model(name)
    language["item.eclipse_dungeons."+name]=["Ritualglut","Astralsplitter","Dungeonschlüssel"][n]
    english["item.eclipse_dungeons."+name]=["Ritual Ember","Astral Fragment","Dungeon Key"][n]
for n,family in enumerate(["scarlet","ashchain","starfall"]):
    for piece in ["helmet","chestplate","leggings","boots"]:
        name=family+"_"+piece
        pix(textures/(name+".png"),16,16,icon(name,12+n,"armor"))
        model(name)
        language["item.eclipse_dungeons."+name]=family.title()+" "+{"helmet":"Helm","chestplate":"Brustplatte","leggings":"Beinschutz","boots":"Stiefel"}[piece]
        english["item.eclipse_dungeons."+name]=family.title()+" "+piece.title()
    for layer in [1,2]:
        # 64x32 armor skin aligned to vanilla humanoid UV regions.
        # Custom family palette with plating, trim and material noise.
        tint=[(152,38,68),(134,75,44),(97,90,175)][n]
        def ap(x,y):
            if ((x+y)%19)<4: return (*(min(255,int(v*1.25)) for v in tint),255)
            if (x+y*n)%11<2: return (36,38,51,255)
            return (*tint,255)
        pix(assets/"textures/models/armor"/(family+"_layer_"+str(layer)+".png"),64,32,ap)
language["itemGroup.eclipse_dungeons"]="ECLIPSE Dungeons & Bosse"
english["itemGroup.eclipse_dungeons"]="ECLIPSE Dungeons & Bosses"
for path,d in ((langpath,language),(english_path,english)):
    path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")

# Set entity drops. Relics and elite trophies are already emitted via the existing
# die() implementations. Avoid duplicating those drops here.
loot=data/"loot_tables/entities"
loot.mkdir(parents=True,exist_ok=True)
for bid,_ in BOSSES:
    pools=[
      {"rolls":1,"entries":[{"type":"minecraft:item","name":"eclipse_dungeons:"+bid+"_blade"}]},
      {"rolls":1,"entries":[{"type":"minecraft:item","name":"eclipse_dungeons:ritual_ember","functions":[{"function":"minecraft:set_count","count":{"min":2,"max":4}}]}]}
    ]
    (loot/(bid+".json")).write_text(json.dumps({"type":"minecraft:entity","pools":pools},indent=2)+"\n")
for bid in ELITES:
    (loot/(bid+".json")).write_text(json.dumps({"type":"minecraft:entity","pools":[
       {"rolls":1,"entries":[{"type":"minecraft:item","name":"eclipse_dungeons:ritual_ember"}]}]},indent=2)+"\n")

recipes=data/"recipes"
recipes.mkdir(parents=True,exist_ok=True)
shapes={"helmet":["NNN","N N"],"chestplate":["N N","NNN","NNN"],"leggings":["NNN","N N","N N"],"boots":["N N","N N"]}
for family in ["scarlet","ashchain","starfall"]:
    for part,shape in shapes.items():
        recipe={"type":"minecraft:crafting_shaped","pattern":shape,
            "key":{"N":{"item":"minecraft:netherite_ingot"}},
            "result":{"item":"eclipse_dungeons:"+family+"_"+part,"count":1}}
        (recipes/(family+"_"+part+".json")).write_text(json.dumps(recipe,indent=2)+"\n")

# Separate key recipe; 4 ritual embers and one astral fragment.
(recipes/"dungeon_key.json").write_text(json.dumps({
    "type":"minecraft:crafting_shaped","pattern":[" R ","RAR"," R "],
    "key":{"R":{"item":"eclipse_dungeons:ritual_ember"},
           "A":{"item":"eclipse_dungeons:astral_fragment"}},
    "result":{"item":"eclipse_dungeons:dungeon_key","count":1}},indent=2)+"\n")
# Put astral fragments into existing vaults: 1 reward on dungeon victory.
for file in (data/"loot_tables/chests").rglob("*.json"):
    obj=json.loads(file.read_text())
    if any(t in file.name for t in ("vault","boss_reward","hidden")):
        obj.setdefault("pools",[]).append({"rolls":1,"entries":[
            {"type":"minecraft:item","name":"eclipse_dungeons:astral_fragment"}]})
        file.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")

# No placeholders: verify registered item model resources and namespaces.
assert len(list(loot.glob("*.json")))==20
assert len(list((data/"worldgen/structure").glob("*.json")))==20
assert len(list((data/"structures").rglob("*.nbt")))==284
assert len(list((assets/"sounds").rglob("*.ogg")))==53
assert len([x for x in (itemmodels).glob("*_spawn_egg.json")])==20
for file in resources.rglob("*.json"):
    json.loads(file.read_text())
print("v0.8 generated: 20 spawn egg models, 14 boss blades, 14 loot tables, "
      "6 elite loot tables, 12 armor pieces, 14 crafting recipes, 20 fixed structures.")
