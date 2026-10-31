#!/usr/bin/env python3
"""CP14 v2.83 after the unified v278-v282 HUD/Oculus chain.

Fix two client UX issues not covered by v282:
1. Oculus scroll and mouse-drag must pass LOCAL GUI coordinates to
   the tab renderer: old code translated click and release only.
2. SkillPointPanel computed XP/skill-point labels once in its Java
   constructor. Learning a skill changed server/client synced points
   but the visible panel stayed stale until it was recreated. Refresh
   only when the local player's tickCount advances (20 times/sec),
   without sending any new packets or querying the server directly.

The existing server-authored skill-purchase logic and registry stay
untouched. This is a GUI SOURCE patch; needs manual client smoke.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v283_cp14_occulus_live_point_panel_mouse_coords.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
screen=base/"client/gui/occulus/OcculusScreen.java"
code=screen.read_text(encoding="utf-8")
before='''    @Override
    public boolean mouseReleased(double pMouseX, double pMouseY, int pButton) {'''
after='''    /** Oculus draws its children in a translated pose. Dragging
     * and scrolling must use the SAME local coordinate frame as
     * mouseClicked()/mouseReleased(), otherwise skill-tree panning
     * jumps at nonzero viewport offsets.
     */
    @Override
    public boolean mouseDragged(double pMouseX,double pMouseY,int pButton,
                                double dragX,double dragY){
        return super.mouseDragged(pMouseX-posX,pMouseY-posY,
                                  pButton,dragX,dragY);
    }
    @Override
    public boolean mouseScrolled(double pMouseX,double pMouseY,double delta){
        return super.mouseScrolled(pMouseX-posX,pMouseY-posY,delta);
    }

    @Override
    public boolean mouseReleased(double pMouseX, double pMouseY, int pButton) {'''
if code.count(before)!=1 or "public boolean mouseDragged(" in code:
 raise RuntimeError("CP14 v283 Oculus mouseReleased/screen drift")
screen.write_text(code.replace(before,after,1),encoding="utf-8")

panel=base/"client/gui/occulus/SkillPointPanel.java"
code=panel.read_text(encoding="utf-8")
before='''    private final Font font;
    private final List<Component> skillPointText;'''
after='''    private final Font font;
    private final Player player;
    private List<Component> skillPointText=List.of();
    private int lastRefreshedTick=Integer.MIN_VALUE;'''
if code.count(before)!=1:raise RuntimeError("SkillPointPanel field source drift")
code=code.replace(before,after,1)
before='''        this.font = font;
        ArsMagicaAPI api = ArsMagicaAPI.get();
        this.skillPointText = api.getSkillPointRegistry()
                                 .getValues()
                                 .stream()
                                 .filter(e -> e != AMSkillPoints.NONE.get())
                                 .map(point -> {
                                     int skillPoint = api.getSkillHelper().getSkillPoint(player, point);
                                     return point.getDisplayName().copy().append(" : " + skillPoint).withStyle(Style.EMPTY.withColor(point.color()));
                                 }).collect(Collectors.toList());
        this.setWidth(skillPointText.stream().mapToInt(font::width).max().orElse(0) + 6);'''
after='''        this.font = font;
        this.player=player;
        refreshSkillPoints();'''
if code.count(before)!=1:raise RuntimeError("SkillPointPanel constructor source drift")
code=code.replace(before,after,1)
before='''    @Override
    protected void renderWidget(GuiGraphics graphics, int pMouseX, int pMouseY, float pPartialTick) {
        graphics.pose().pushPose();'''
after='''    /** Client data mirror: one refresh per PLAYER tick, not 60+
     * recomputations per rendered frame, and no extra network request.
     */
    private void refreshSkillPoints(){
        if(player==null){
            skillPointText=List.of();
            setWidth(6);
            return;
        }
        ArsMagicaAPI api=ArsMagicaAPI.get();
        skillPointText=api.getSkillPointRegistry().getValues().stream()
            .filter(e -> e!=AMSkillPoints.NONE.get())
            .map(point -> {
                int amount=api.getSkillHelper().getSkillPoint(player,point);
                return point.getDisplayName().copy().append(" : "+amount)
                    .withStyle(Style.EMPTY.withColor(point.color()));
            }).collect(Collectors.toList());
        setWidth(skillPointText.stream().mapToInt(font::width).max().orElse(0)+6);
    }

    @Override
    protected void renderWidget(GuiGraphics graphics, int pMouseX, int pMouseY, float pPartialTick) {
        if(player!=null && player.tickCount!=lastRefreshedTick){
            lastRefreshedTick=player.tickCount;
            refreshSkillPoints();
        }
        graphics.pose().pushPose();'''
if code.count(before)!=1:raise RuntimeError("SkillPointPanel widget source drift")
panel.write_text(code.replace(before,after,1),encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.282")!=1:
 raise RuntimeError("CP14 v2.83 MUST follow unified CP14 v282")
props.write_text(v.replace("mod_version=1.5.0-restored.282",
                           "mod_version=1.5.0-restored.283"),encoding="utf-8")
print("CP14 v2.83: Oculus GUI-local drag/zoom + live SkillPointPanel totals, no server-side change; SOURCE ONLY")
