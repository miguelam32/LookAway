import shutil, sys
p = "app/src/main/java/com/example/lookaway/LookAwayMasterEngine.java"
shutil.copy(p, p + ".bak4")
s = open(p, encoding="utf-8").read()

a1 = "    private double currentMatchThreshold = 0.85;\n"
a2 = "            Core.MinMaxLocResult mmr = Core.minMaxLoc(result);\n"
if s.count(a1) != 1 or s.count(a2) != 1:
    sys.exit("anchors no coinciden, no se toco nada")

f1 = a1 + "    private final java.util.HashMap<String, Long> dbgLastLog = new java.util.HashMap<>();\n"
f2 = a2 + '''            if (attempt == 0) {
                long nowDbg = System.currentTimeMillis();
                Long lastDbg = dbgLastLog.get(template.name);
                if (lastDbg == null || nowDbg - lastDbg > 1000) {
                    dbgLastLog.put(template.name, nowDbg);
                    Log.d("LookAway", "SCORE_DBG name=" + template.name +
                            " best=" + mmr.maxVal +
                            " thr=" + currentMatchThreshold +
                            " at=" + (int) mmr.maxLoc.x + "," + (int) (mmr.maxLoc.y + yOffset) +
                            " slice=" + slice.cols() + "x" + slice.rows() +
                            " tpl=" + template.grayMat.cols() + "x" + template.grayMat.rows());
                }
            }
'''
s = s.replace(a1, f1).replace(a2, f2)
open(p, "w", encoding="utf-8").write(s)
print("ok")
