package com.eclipse.restoration.flicker;

import java.util.Locale;
import java.util.Objects;

/**
 * Server-authoritative Flicker Habitat settings. This class is intentionally
 * independent of Minecraft classes so it can be exercised before the Forge
 * integration stage. Its stable IDs are used by the GUI/network adapter.
 *
 * Staging component: NOT yet wired into Ars Magica Legacy's block entity.
 */
public final class FlickerHabitatSettings {
    public enum Operator {
        ITEM_TRANSPORT("item_transport"),
        LIGHT("light"),
        INTERDICTION("interdiction"),
        GENTLE_RAINS("gentle_rains"),
        NATURES_BOUNTY("natures_bounty");

        private final String id;
        Operator(String id) { this.id = id; }
        public String id() { return id; }
        public static Operator fromId(String id) {
            for (Operator operator : values()) {
                if (operator.id.equals(id)) return operator;
            }
            throw new IllegalArgumentException("Unknown Flicker operator: " + id);
        }
    }

    public static final int MAX_RADIUS = 6; // 13x13 habitat footprint
    private Operator operator;
    private boolean enabled;
    private int radius;
    private long revision;

    public FlickerHabitatSettings(Operator operator, boolean enabled, int radius) {
        this.operator = Objects.requireNonNull(operator, "operator");
        this.enabled = enabled;
        this.radius = validateRadius(radius);
    }

    private static int validateRadius(int value) {
        if (value < 1 || value > MAX_RADIUS) {
            throw new IllegalArgumentException("Radius must be between 1 and " + MAX_RADIUS);
        }
        return value;
    }

    public synchronized Snapshot snapshot() {
        return new Snapshot(operator.id(), enabled, radius, revision);
    }

    /**
     * Apply an atomic, compare-and-set style update from a player's GUI.
     * The caller MUST validate access rights, block distance, chunk ownership
     * and packet dimensions before invoking this method on the server thread.
     */
    public synchronized boolean update(long expectedRevision, String requestedOperator,
                                       boolean requestedEnabled, int requestedRadius) {
        if (expectedRevision != revision) return false;
        Operator replacement = Operator.fromId(requestedOperator);
        int newRadius = validateRadius(requestedRadius);
        if (operator == replacement && enabled == requestedEnabled && radius == newRadius) return true;
        operator = replacement;
        enabled = requestedEnabled;
        radius = newRadius;
        revision++;
        return true;
    }

    public synchronized void load(String operatorId, boolean enabled, int radius, long revision) {
        this.operator = Operator.fromId(Objects.requireNonNull(operatorId));
        this.enabled = enabled;
        this.radius = validateRadius(radius);
        if (revision < 0) throw new IllegalArgumentException("Negative revision");
        this.revision = revision;
    }

    public record Snapshot(String operatorId, boolean enabled, int radius, long revision) {
        public Snapshot {
            Objects.requireNonNull(operatorId);
        }
    }
}
