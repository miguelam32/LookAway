import shutil, sys
p = "app/src/main/java/com/example/lookaway/LookAwayMasterEngine.java"
shutil.copy(p, p + ".bak5")
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit("ANCHOR NO COINCIDE (%d veces): %r" % (n, old[:70]))
    s = s.replace(old, new)

# A: campos y helpers
rep("    private final java.util.HashMap<String, Long> dbgLastLog = new java.util.HashMap<>();\n",
"""    private final java.util.HashMap<String, Long> dbgLastLog = new java.util.HashMap<>();
    private final StringBuilder dbgLines = new StringBuilder();
    private int dbgLineCount = 0;
    private long dbgToastLast = 0;
    private android.widget.Toast dbgToastObj = null;

    private synchronized void dbgAppend(String line) {
        if (dbgLineCount >= 8) return;
        dbgLines.append(line).append("\\n");
        dbgLineCount++;
    }

    private synchronized void dbgReset() {
        dbgLines.setLength(0);
        dbgLineCount = 0;
    }

    private void dbgFlush() {
        final String msg;
        synchronized (this) {
            long now = System.currentTimeMillis();
            if (now - dbgToastLast < 1500) return;
            dbgToastLast = now;
            msg = dbgLines.toString();
        }
        new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> {
            try {
                if (dbgToastObj != null) dbgToastObj.cancel();
                dbgToastObj = android.widget.Toast.makeText(getApplicationContext(), msg, android.widget.Toast.LENGTH_LONG);
                dbgToastObj.show();
            } catch (Exception ignored) {}
        });
    }
""")

# B: resumen al inicio del ciclo
rep("        int marginHeight = (int) (height * marginPercentage);\n",
"""        int marginHeight = (int) (height * marginPercentage);

        dbgReset();
        dbgAppend("scr=" + width + "x" + height + " luz=" + (int) Core.mean(grayScreen).val[0] +
                " roi=" + roiMode + " margen=" + marginHeight + "px tpl=" +
                (targetTemplates == null ? -1 : targetTemplates.size()) +
                " thr=" + currentMatchThreshold);
""")

# C: mostrar al final del ciclo
rep("        grayScreen.release();\n",
    "        dbgFlush();\n        grayScreen.release();\n")

# D: mejor score por template
rep("        Imgproc.matchTemplate(slice, template.grayMat, result, Imgproc.TM_CCOEFF_NORMED);\n",
"""        Imgproc.matchTemplate(slice, template.grayMat, result, Imgproc.TM_CCOEFF_NORMED);
        {
            Core.MinMaxLocResult dbgM = Core.minMaxLoc(result);
            dbgAppend(template.name + " best=" + String.format(java.util.Locale.US, "%.2f", dbgM.maxVal) +
                    " @" + (int) dbgM.maxLoc.x + "," + (int) (dbgM.maxLoc.y + yOffset) +
                    " tpl=" + template.grayMat.cols() + "x" + template.grayMat.rows());
        }
""")

# E: templates que se saltan por ser mas grandes que la zona
rep("            if (template.grayMat.cols() <= slice.cols() && template.grayMat.rows() <= slice.rows()) {\n",
"""            if (!(template.grayMat.cols() <= slice.cols() && template.grayMat.rows() <= slice.rows())) {
                dbgAppend(template.name + " MAS GRANDE QUE LA ZONA " + template.grayMat.cols() + "x" + template.grayMat.rows());
            }
            if (template.grayMat.cols() <= slice.cols() && template.grayMat.rows() <= slice.rows()) {
""")

# F: aviso de tap
rep("            hasTappedDuringSession = true;\n",
"""            dbgAppend("TAP " + template.name + " " + clickX + "," + clickY + " s=" + String.format(java.util.Locale.US, "%.2f", mmr.maxVal));
            hasTappedDuringSession = true;
""")

# G: piso de umbral 0.70 -> 0.50
rep('Math.max(0.70, prefs.getInt("match_accuracy", 80) / 100.0)',
    'Math.max(0.50, prefs.getInt("match_accuracy", 80) / 100.0)')

open(p, "w", encoding="utf-8").write(s)
print("ok")
