package dev.mceclipse.weaponcaseloot;

import java.util.Locale;

/** Conservative recognizer for generated structure chest loot tables. */
public final class CrossModChestRules {
    private CrossModChestRules() {}

    public static boolean eligible(String id) {
        if (id == null || id.isBlank()) return false;
        int colon = id.indexOf(':');
        if (colon <= 0 || colon == id.length()-1) return false;
        String path = id.substring(colon+1).toLowerCase(Locale.ROOT);
        boolean chest = path.startsWith("chests/") || path.contains("/chests/")
            || path.startsWith("chest/") || path.contains("/chest/")
            || ((path.startsWith("structures/") || path.startsWith("dungeons/"))
                && (path.contains("chest") || path.contains("treasure")));
        if (!chest) return false;
        return !path.contains("spawn_bonus_chest") && !path.contains("bonus_chest")
            && !path.contains("starter_chest") && !path.contains("starting_chest")
            && !path.contains("player_chest") && !path.endsWith("/empty");
    }

    public static boolean handledByOriginal(String id) {
        for (String t : ChestLootRules.CURRENT_TABLE_IDS) if (t.equals(id)) return true;
        return false;
    }

    public static boolean handledByTierThree(String id) {
        for (TierThreeChestLootRules.Table t : TierThreeChestLootRules.TABLES)
            if (t.lootTable().equals(id)) return true;
        return false;
    }

    public static boolean isVanilla(String id) { return id != null && id.startsWith("minecraft:"); }

    public static int boostedPercent(int original, int multiplierPercent) {
        if (original <= 0 || multiplierPercent <= 0) return 0;
        return Math.min(100, (original * multiplierPercent + 99) / 100);
    }

    public static int boostedBasisPoints(int original, int multiplier) {
        if (original <= 0 || multiplier <= 0) return 0;
        return Math.min(10000, original * multiplier);
    }
}
