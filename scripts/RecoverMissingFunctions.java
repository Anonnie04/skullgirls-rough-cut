// Retry failed exports without reanalyzing or modifying the Ghidra database.
import java.nio.file.Files;
import java.nio.file.Path;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileOptions;
import ghidra.app.script.GhidraScript;

public class RecoverMissingFunctions extends GhidraScript {
    @Override
    protected void run() throws Exception {
        Path output = Path.of(getScriptArgs()[0]);
        Files.createDirectories(output);
        String export = Files.readString(output.getParent().resolve("SkullGirls.cpp"));
        if (!export.contains("// Executable SHA-256 " + currentProgram.getExecutableSHA256()))
            throw new IllegalStateException("Export and Ghidra executable hashes differ");
        println("Executable SHA-256 " + currentProgram.getExecutableSHA256());
        for (String line : Files.readAllLines(output.getParent().resolve("functions.tsv"))) {
            String[] fields = line.split("\t", -1);
            if (fields.length < 3 || !fields[1].equals("failed")) continue;
            monitor.checkCancelled();
            var function = getFunctionAt(toAddr(fields[0]));
            if (function == null) throw new IllegalStateException("Missing function " + fields[0]);
            // A fresh process prevents a timed-out function poisoning the next retry.
            DecompInterface decompiler = new DecompInterface();
            try {
                DecompileOptions options = new DecompileOptions();
                options.grabFromProgram(currentProgram);
                decompiler.setOptions(options);
                decompiler.toggleSyntaxTree(false);
                if (!decompiler.openProgram(currentProgram))
                    throw new IllegalStateException(decompiler.getLastMessage());
                var result = decompiler.decompileFunction(function, 300, monitor);
                if (!result.decompileCompleted() || result.getDecompiledFunction() == null)
                    throw new IllegalStateException(fields[0] + ": " + result.getErrorMessage());
                Files.writeString(output.resolve(fields[0] + ".cpp"),
                    "\n// " + fields[0] + " " + fields[2] + "\n" + result.getDecompiledFunction().getC());
                println("Recovered " + fields[0] + " " + fields[2]);
            } finally {
                decompiler.dispose();
            }
        }
    }
}
