#!/usr/bin/env python3
"""CP14 v2.73 – make existing CP12 Broom and Air Sled actually
animate while idling and travelling. Both already have registered
Forge EntityTypes, correct models, real textures and renderers.
Do not register new entities or alter movement/flight physics.
Modern client-only bone motion:
  Broom: hover bob, pitch/lean toward flight, brush sway on movement;
  Air Sled: gentle hover, opposing counter-rotating magical cores,
  spin accelerates smoothly with flight speed.
Animation values clamped, deterministic from age and client-synced
entity velocity. No packets, global state or server AI mutations.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v273_cp14_broom_sled_smooth_flight_animations.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/model"
def patch(name,old,new):
 p=base/name;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP14 flight animation source drift "+name)
 p.write_text(s.replace(old,new,1),encoding="utf-8")

patch("EclipseMagicBroomModel.java",
 '''        float swing=Math.max(-.55f,Math.min(.55f,
            (float)Math.sin(age*.3f)*amount*.55f));
        handle.xRot=swing;brush.xRot=swing;''',
 '''        // CP14: visible hovering even when standing still. Velocity
        // is client-synced; all changes are ONLY to rendered bones.
        double horizontal=broom.getDeltaMovement().horizontalDistance();
        float speed=(float)Math.min(1d,Math.max(0d,horizontal*4d));
        float bob=(float)Math.sin(age*.16f)*(.38f+.20f*speed);
        float sweep=(float)Math.sin(age*(.16f+.12f*speed))
                         *(.07f+.25f*speed);
        float forwardPitch=Math.min(.45f,speed*.28f);
        handle.y=-4f+bob;
        brush.y=-4f+bob;
        handle.xRot=forwardPitch+sweep;
        brush.xRot=forwardPitch+sweep;
        handle.zRot=(float)Math.sin(age*.09f)*.08f;
        brush.zRot=handle.zRot;
        handle.yRot=(float)Math.sin(age*.10f)*.05f;
        brush.yRot=handle.yRot;''')

patch("EclipseAirSledModel.java",
 '''        float angle=ageInTicks*.050f;
        first.xRot=angle+.7853982f;
        first.yRot=angle;
        first.zRot=angle+.7853982f;
        second.xRot=-angle;
        second.yRot=-angle;
        second.zRot=angle-.7853982f;''',
 '''        // CP14: hovering magical cores, with counter-spin becoming
        // visibly faster as the player flies. This NEVER affects
        // position, velocity, collision or rider handling.
        float speed=(float)Math.min(1d,
            Math.max(0d,entity.getDeltaMovement().horizontalDistance()*4d));
        float angle=ageInTicks*(.050f+.080f*speed);
        float bob=(float)Math.sin(ageInTicks*.19f)*(.25f+.20f*speed);
        first.y=10f+bob;
        second.y=10f-bob*.50f;
        first.xRot=angle+.7853982f;
        first.yRot=angle;
        first.zRot=angle+.7853982f;
        second.xRot=-angle;
        second.yRot=-angle;
        second.zRot=angle-.7853982f;''')

p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.272")!=1:
 raise RuntimeError("v2.73 after v2.72")
p.write_text(s.replace("mod_version=1.5.0-restored.272",
                      "mod_version=1.5.0-restored.273"),encoding="utf-8")
print("CP14 v2.73: Broom + Air Sled animated idle/flight bob and velocity-responsive tilt/counterspin, no server physics change")
