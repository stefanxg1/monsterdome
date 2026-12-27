#!/bin/bash
# low priority, 3 threads, no window
powershell -NoProfile -Command "\$p = Start-Process -FilePath 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' -ArgumentList '-b','--factory-startup','-t','3','--python-exit-code','3','-P','$1' -PassThru -NoNewWindow -RedirectStandardOutput '$1.log' -RedirectStandardError '$1.err'; \$h = \$p.Handle; try { \$p.PriorityClass = 'BelowNormal' } catch {}; if (-not \$p.WaitForExit(110000)) { \$p.Kill(); 'timed out' }; 'exit ' + \$p.ExitCode"
grep -E "PROBE|Error|Traceback|line |Saved" "$1.log" "$1.err" -h | head -40
