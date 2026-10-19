package com.eclipse.restoration.flicker;

/**
 * Run from the repository root with a Java 17 JDK:
 * javac -d /tmp/eclipse-flicker-check arsmagica-staging/v0.29/src/main/java/com/eclipse/restoration/flicker/FlickerHabitatSettings.java arsmagica-staging/v0.29/src/test/java/com/eclipse/restoration/flicker/FlickerHabitatSettingsTest.java
 * java -ea -cp /tmp/eclipse-flicker-check com.eclipse.restoration.flicker.FlickerHabitatSettingsTest
 */
public final class FlickerHabitatSettingsTest {
    private static void rejects(Runnable action) {
        try { action.run(); }
        catch (IllegalArgumentException expected) { return; }
        throw new AssertionError("Expected IllegalArgumentException");
    }

    public static void main(String[] args) {
        FlickerHabitatSettings settings = new FlickerHabitatSettings(
            FlickerHabitatSettings.Operator.GENTLE_RAINS, true, 6);
        var initial = settings.snapshot();
        assert initial.revision() == 0;
        assert initial.operatorId().equals("gentle_rains");
        assert settings.update(0, "natures_bounty", true, 4);
        assert settings.snapshot().revision() == 1;
        assert !settings.update(0, "light", false, 2);
        assert settings.snapshot().operatorId().equals("natures_bounty");
        rejects(() -> settings.update(1, "unregistered", true, 4));
        rejects(() -> settings.update(1, "light", true, 7));
        assert settings.snapshot().revision() == 1;
        settings.load("item_transport", false, 3, 42);
        assert settings.snapshot().revision() == 42;
        assert settings.snapshot().operatorId().equals("item_transport");
        System.out.println("PASS: Flicker habitat GUI state, version checks, validation and load");
    }
}
