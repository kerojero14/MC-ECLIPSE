#!/usr/bin/env python3
"""v0.44: In-world Altar UI, retaining the existing spell recipe screens.

Sneak-use the altar for a detailed current reagent preview. Normal use gives
a compact action-bar next-step prompt and checks assembled power/lever/book.
This makes the real crafting system inspectable without replacing its GUI.
"""
from pathlib import Path
import sys
if len(sys.argv) != 2:
    raise SystemExit("Usage: v044_altar_status_ui.py arsmagica-upstream")
root = Path(sys.argv[1])
path = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/altar/AltarCoreBlock.java"
s = path.read_text(encoding="utf-8")
if "class AltarCoreBlock extends Block implements EntityBlock" not in s:
    raise RuntimeError("Wrong original AltarCoreBlock baseline")
imports = (
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellIngredient;\n"
    "import net.minecraft.network.chat.Component;\n"
    "import net.minecraft.world.InteractionHand;\n"
    "import net.minecraft.world.InteractionResult;\n"
    "import net.minecraft.world.entity.player.Player;\n"
    "import net.minecraft.world.phys.BlockHitResult;\n"
    "import java.util.Queue;\n"
)
needle = "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;\n"
if s.count(needle) != 1:
    raise RuntimeError("Missing altar import insertion anchor")
s = s.replace(needle, needle + imports, 1)
needle = "    @Override\n    public BlockEntity newBlockEntity(BlockPos pPos, BlockState pState) {"
if s.count(needle) != 1:
    raise RuntimeError("Missing altar activation lifecycle")
block = """    /**
     * AM2-compatible altar recipe inspector: no second inventory, no fake
     * ingredients, and no server-to-client custom packet required.
     * The existing SpellRecipeScreen still shows the entire original book.
     */
    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos,
                                 Player player, InteractionHand hand, BlockHitResult hit) {
        if (level.isClientSide()) return InteractionResult.SUCCESS;
        if (!(level.getBlockEntity(pos) instanceof AltarCoreBlockEntity altar))
            return InteractionResult.PASS;

        boolean detailed = player.isShiftKeyDown();
        Component feedback;
        if (!state.getValue(FORMED)) {
            feedback = Component.literal("Crafting altar: multiblock structure incomplete");
        } else if (altar.getBook().isEmpty()) {
            feedback = Component.literal("Crafting altar: place a spell recipe on its lectern");
        } else if (!altar.isLeverActive()) {
            feedback = Component.literal("Crafting altar: activate the lever to craft");
        } else if (!altar.hasEnoughPower()) {
            feedback = Component.literal("Crafting altar: insufficient structure/cap power");
        } else {
            Queue<ISpellIngredient> recipe = altar.getRecipe();
            if (recipe == null) {
                feedback = Component.literal("Crafting altar: spell recipe invalid");
            } else if (recipe.isEmpty()) {
                feedback = Component.literal("Crafting altar: ritual completing");
            } else {
                ISpellIngredient next = recipe.peek();
                Component ingredient = next == null || next.getTooltip().isEmpty()
                        ? Component.literal("unknown ingredient") : next.getTooltip().get(0);
                feedback = Component.literal("Altar ingredient: ")
                        .append(ingredient)
                        .append(Component.literal(" x" + (next == null ? 0 : next.getCount())
                                + " | remaining steps: " + recipe.size()));
            }
        }
        player.displayClientMessage(feedback, !detailed);
        return InteractionResult.CONSUME;
    }

"""
s = s.replace(needle, block + needle, 1)
path.write_text(s, encoding="utf-8")
print("PASS v0.44: actual in-world altar ingredient/structure/status inspector")
