package com.mceclipse.eclipse;

import java.util.EnumMap;
import java.util.Map;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.SoundType;
import net.minecraftforge.registries.RegistryObject;

/** Material statistics and ten real weapon/tool/armor items per ore family. */
final class OreTypes {
    private OreTypes() {}

    enum Kind {
        SWORD("sword"), PICKAXE("pickaxe"), AXE("axe"), SHOVEL("shovel"),
        HOE("hoe"), HELMET("helmet"), CHESTPLATE("chestplate"),
        LEGGINGS("leggings"), BOOTS("boots"), HAMMER("hammer");
        final String suffix;
        Kind(String suffix) { this.suffix = suffix; }
        static Kind[] tools() {
            return new Kind[]{SWORD,PICKAXE,AXE,SHOVEL,HOE,HAMMER};
        }
    }

    static final class Family {
        final String name;
        final String host;
        final int rank;
        final int index;
        final OreTier tier;
        final OreArmorMaterial armor;
        final Map<Kind, RegistryObject<Item>> gear = new EnumMap<>(Kind.class);
        RegistryObject<Item> raw;
        RegistryObject<Item> ingot;
        RegistryObject<Item> refined;
        RegistryObject<Block> block;
        RegistryObject<Block> deepslate;
        Family(String name, String host, int rank, int index) {
            this.name = name;
            this.host = host;
            this.rank = rank;
            this.index = index;
            this.tier = new OreTier(this);
            this.armor = new OreArmorMaterial(this);
        }
        Item material() {
            return (refined != null ? refined : ingot).get();
        }
        ItemStack equipmentStack(Kind kind) {
            RegistryObject<Item> entry = gear.get(kind);
            if(entry == null) throw new IllegalStateException(name + " missing gear: " + kind);
            return new ItemStack(entry.get());
        }
        float attackBonus() {
            float[] bonus = {1.3f,2.2f,3.0f,4.2f,5.7f,7.0f};
            return bonus[rank] + (index % 4) * .17f;
        }
        int durability() {
            int[] base = {225, 460, 875, 1375, 2030, 2850};
            return base[rank] + (index % 5) * (25 + rank * 8);
        }
        float speed() {
            float[] base = {5.8f,7.1f,8.4f,10.0f,11.7f,13.1f};
            return base[rank] + (index % 3) * .23f;
        }
        int enchantment() {
            int[] base = {9,13,17,20,23,26};
            return base[rank] + (index % 4);
        }
        int armorDurability() {
            int[] bases = {12,19,26,34,41,48};
            return bases[rank] + (index % 3);
        }
        int defense(ArmorItem.Type type) {
            final int[][] values = {
                {1,2,3,1}, {2,3,4,2}, {2,4,5,2},
                {3,5,7,3}, {3,6,8,3}, {4,7,9,4}
            };
            int slot = switch(type) {
                case BOOTS -> 0; case LEGGINGS -> 1;
                case CHESTPLATE -> 2; case HELMET -> 3;
            };
            return values[rank][slot];
        }
        float toughness() {
            return new float[]{0,0,.5f,1.5f,2.5f,3.5f}[rank];
        }
    }

    private static final class OreTier implements Tier {
        private final Family f;
        OreTier(Family f) {this.f=f;}
        @Override public int getUses() { return f.durability(); }
        @Override public float getSpeed() { return f.speed(); }
        @Override public float getAttackDamageBonus() { return f.attackBonus(); }
        @Override public int getLevel() {return Math.min(4,1+f.rank);}
        @Override public int getEnchantmentValue(){return f.enchantment();}
        @Override public Ingredient getRepairIngredient(){return Ingredient.of(f.material());}
    }

    private static final class OreArmorMaterial implements ArmorMaterial {
        private final Family f;
        OreArmorMaterial(Family f) {this.f=f;}
        @Override public int getDurabilityForType(ArmorItem.Type type) {
            int multiplier = switch(type) {
                case BOOTS -> 13; case LEGGINGS -> 15;
                case CHESTPLATE -> 16; case HELMET -> 11;
            };
            return multiplier * f.armorDurability();
        }
        @Override public int getDefenseForType(ArmorItem.Type type){return f.defense(type);}
        @Override public int getEnchantmentValue(){return f.enchantment();}
        @Override public SoundEvent getEquipSound(){return f.rank>=4 ? SoundEvents.ARMOR_EQUIP_NETHERITE : SoundEvents.ARMOR_EQUIP_IRON;}
        @Override public Ingredient getRepairIngredient(){return Ingredient.of(f.material());}
        @Override public String getName(){return EclipseMod.ID+":"+f.name;}
        @Override public float getToughness(){return f.toughness();}
        @Override public float getKnockbackResistance(){return f.rank>=5?.13f:f.rank>=4?.07f:0f;}
    }

    interface OreEquipment {
        Family family();
        Kind kind();
    }
    static Item.Properties itemProps(Family f) {
        Item.Properties p = new Item.Properties().rarity(switch(f.rank) {
            case 0 -> Rarity.COMMON;
            case 1,2 -> Rarity.UNCOMMON;
            case 3 -> Rarity.RARE;
            default -> Rarity.EPIC;
        });
        if(f.rank>=4)p.fireResistant();
        return p;
    }
    static Item makeGear(Family f, Kind kind) {
        Item.Properties p=itemProps(f);
        return switch(kind) {
            case SWORD -> new OreSword(f,p);
            case PICKAXE -> new OrePickaxe(f,p);
            case AXE -> new OreAxe(f,p);
            case SHOVEL -> new OreShovel(f,p);
            case HOE -> new OreHoe(f,p);
            case HAMMER -> new OreHammer(f,p);
            case HELMET -> new OreArmor(f,ArmorItem.Type.HELMET,kind,p);
            case CHESTPLATE -> new OreArmor(f,ArmorItem.Type.CHESTPLATE,kind,p);
            case LEGGINGS -> new OreArmor(f,ArmorItem.Type.LEGGINGS,kind,p);
            case BOOTS -> new OreArmor(f,ArmorItem.Type.BOOTS,kind,p);
        };
    }

    private static final class OreSword extends SwordItem implements OreEquipment {
        final Family family;
        OreSword(Family f,Properties p) {super(f.tier,3,-2.4f,p);family=f;}
        public Family family(){return family;}
        public Kind kind(){return Kind.SWORD;}
    }
    private static final class OrePickaxe extends PickaxeItem implements OreEquipment {
        final Family family;
        OrePickaxe(Family f,Properties p) {super(f.tier,1,-2.8f,p);family=f;}
        public Family family(){return family;}
        public Kind kind(){return Kind.PICKAXE;}
    }
    private static final class OreAxe extends AxeItem implements OreEquipment {
        final Family family;
        OreAxe(Family f,Properties p) {super(f.tier,4,-3.05f,p);family=f;}
        public Family family(){return family;}
        public Kind kind(){return Kind.AXE;}
    }
    private static final class OreShovel extends ShovelItem implements OreEquipment {
        final Family family;
        OreShovel(Family f,Properties p) {super(f.tier,1.5f,-3.0f,p);family=f;}
        public Family family(){return family;}
        public Kind kind(){return Kind.SHOVEL;}
    }
    private static final class OreHoe extends HoeItem implements OreEquipment {
        final Family family;
        OreHoe(Family f,Properties p) {super(f.tier,-2,-1.0f,p);family=f;}
        public Family family(){return family;}
        public Kind kind(){return Kind.HOE;}
    }
    private static final class OreHammer extends AxeItem implements OreEquipment {
        final Family family;
        OreHammer(Family f,Properties p) {super(f.tier,5.7f,-3.4f,p);family=f;}
        public Family family(){return family;}
        public Kind kind(){return Kind.HAMMER;}
    }
    private static final class OreArmor extends ArmorItem implements OreEquipment {
        final Family family;
        final Kind kind;
        OreArmor(Family f, ArmorItem.Type type,Kind kind,Properties p) {
            super(f.armor,type,p);this.family=f;this.kind=kind;
        }
        public Family family(){return family;}
        public Kind kind(){return kind;}
        @Override
        public String getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, String type) {
            return EclipseMod.ID+":textures/models/armor/"+family.name+
                    (slot == EquipmentSlot.LEGS?"_layer_2.png":"_layer_1.png");
        }
    }
}
