import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class Main {
    record FileEntry(String slot, String format, int version) {}

    record Delivery(Map<String, String> requirements, List<FileEntry> files,
                    Integer approvedVersion) {}

    record Inspection(Delivery delivery, Map<String, List<FileEntry>> grouped) {
        static Inspection index(Delivery delivery) {
            var grouped = new LinkedHashMap<String, List<FileEntry>>();
            for (String slot : delivery.requirements().keySet()) {
                grouped.put(slot, new ArrayList<>());
            }
            for (FileEntry file : delivery.files()) {
                List<FileEntry> candidates = grouped.get(file.slot());
                if (candidates != null) {
                    candidates.add(file);
                }
            }
            return new Inspection(delivery, grouped);
        }
    }

    interface DeliveryRule {
        void inspect(Inspection inspection, List<String> issues);
    }

    abstract static class SlotRule implements DeliveryRule {
        @Override
        public final void inspect(Inspection inspection, List<String> issues) {
            beforeSlots(inspection, issues);
            inspection.grouped().forEach((slot, files) ->
                checkSlot(inspection.delivery(), slot, files, issues));
        }

        protected abstract void beforeSlots(Inspection inspection, List<String> issues);

        protected abstract void checkSlot(Delivery delivery, String slot,
                                          List<FileEntry> files, List<String> issues);
    }

    static final class InventoryRule extends SlotRule {
        @Override
        protected void beforeSlots(Inspection inspection, List<String> issues) {
            if (inspection.grouped().isEmpty()) {
                issues.add("EMPTY_SPEC");
            }
            for (FileEntry file : inspection.delivery().files()) {
                if (!inspection.grouped().containsKey(file.slot())) {
                    issues.add("UNEXPECTED " + file.slot());
                }
            }
        }

        @Override
        protected void checkSlot(Delivery delivery, String slot,
                                 List<FileEntry> files, List<String> issues) {
            if (files.isEmpty()) {
                issues.add("MISSING " + slot);
            } else if (files.size() > 1) {
                issues.add("DUPLICATE " + slot);
            }
        }
    }

    static final class MetadataRule extends SlotRule {
        @Override
        protected void beforeSlots(Inspection inspection, List<String> issues) {
            if (inspection.delivery().approvedVersion() == null) {
                issues.add("NO_APPROVAL");
            }
        }

        @Override
        protected void checkSlot(Delivery delivery, String slot,
                                 List<FileEntry> files, List<String> issues) {
            if (files.size() != 1) {
                return;
            }
            FileEntry file = files.get(0);
            if (!file.format().equals(delivery.requirements().get(slot))) {
                issues.add("FORMAT " + slot);
            }
            Integer approved = delivery.approvedVersion();
            if (approved != null && file.version() != approved) {
                issues.add("VERSION " + slot);
            }
        }
    }

    static final class DeliveryChecker {
        private final List<DeliveryRule> rules = List.of(new InventoryRule(), new MetadataRule());

        List<String> evaluate(Delivery delivery) {
            Inspection inspection = Inspection.index(delivery);
            var issues = new ArrayList<String>();
            for (DeliveryRule rule : rules) {
                rule.inspect(inspection, issues);
            }
            issues.add(0, issues.isEmpty() ? "READY" : "BLOCKED");
            return issues;
        }
    }

    static Delivery readCase(Path path) throws IOException {
        var requirements = new LinkedHashMap<String, String>();
        var files = new ArrayList<FileEntry>();
        Integer approved = null;
        for (String line : Files.readAllLines(path)) {
            String[] row = line.split("\t", -1);
            switch (row[0]) {
                case "A" -> approved = row[1].equals("-") ? null : Integer.valueOf(row[1]);
                case "R" -> requirements.put(row[1], row[2]);
                case "F" -> files.add(new FileEntry(row[1], row[2], Integer.parseInt(row[3])));
                default -> throw new IllegalArgumentException("Invalid case row: " + line);
            }
        }
        return new Delivery(requirements, files, approved);
    }

    public static void main(String[] args) throws IOException {
        if (args.length != 1) {
            throw new IllegalArgumentException("Usage: java Main <exported-case.tsv>");
        }
        new DeliveryChecker().evaluate(readCase(Path.of(args[0]))).forEach(System.out::println);
    }
}
