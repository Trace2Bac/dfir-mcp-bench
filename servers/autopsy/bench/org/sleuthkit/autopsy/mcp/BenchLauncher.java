package org.sleuthkit.autopsy.mcp;

import java.nio.file.Files;
import java.nio.file.Path;
import org.sleuthkit.autopsy.casemodule.Case;
import org.sleuthkit.datamodel.ContentStreamProvider;
import org.sleuthkit.datamodel.SleuthkitCase;

/**
 * Bench stand-in for AutopsyMcpModule, the @OnStart module that starts the
 * MCP HTTP server inside the Autopsy desktop application. It does what that
 * module does at startup, without the NetBeans platform or the GUI: it starts
 * McpServer (Javalin on 127.0.0.1, port from mcp-config.properties, token
 * written to $LOCALAPPDATA/autopsy/mcp/mcp-token) and seeds it with the open
 * case, if any.
 *
 * Arguments: [case database path] [case display name]. With a database path,
 * the case database is opened as Autopsy opens a single-user case
 * (SleuthkitCase.openCase(path, null contentProvider, "Autopsy")) and passed to
 * McpServer.updateCase(). Without one, the server runs with no case open, as
 * Autopsy does before the examiner opens a case.
 *
 * When the server is ready, $LOCALAPPDATA/autopsy/mcp/bench-ready is written so
 * the bench's launch script knows when to start the STDIO wrapper.
 */
public final class BenchLauncher {

    private BenchLauncher() { }

    public static void main(String[] args) throws Exception {
        String dbPath = args.length > 0 ? args[0] : "";
        String caseName = args.length > 1 ? args[1] : "";

        // Open the case database first, so that the wrapper never sees a
        // window in which the server is up but the case not yet loaded.
        SleuthkitCase skCase = null;
        if (!dbPath.isEmpty()) {
            skCase = SleuthkitCase.openCase(dbPath, (ContentStreamProvider) null, "Autopsy");
            if (caseName.isEmpty()) {
                caseName = Path.of(dbPath).getParent() != null
                        ? Path.of(dbPath).getParent().getFileName().toString()
                        : "case";
            }
        }

        McpServer server = new McpServer();
        server.start();
        if (skCase != null) {
            server.updateCase(new Case(skCase, caseName));
        }

        String localAppData = System.getenv("LOCALAPPDATA");
        Path mcpDir = (localAppData != null && !localAppData.isEmpty())
                ? Path.of(localAppData, "autopsy", "mcp")
                : Path.of(System.getProperty("user.home"), "AppData", "Local", "autopsy", "mcp");
        Path ready = mcpDir.resolve("bench-ready");
        Files.writeString(ready, skCase != null ? "case " + caseName : "no case");
        ready.toFile().deleteOnExit();

        // Javalin's threads keep the JVM alive; the launch script stops it.
        Thread.currentThread().join();
    }
}
