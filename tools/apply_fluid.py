from pathlib import Path
import shutil
import sys

project=Path(sys.argv[1])
root=project/"app/src/main/java"
p=root/"com/mdo/torchtest/MainActivity.kt"
s=p.read_text()
def rep(a,b,n=1):
    global s
    if s.count(a)!=n:
        raise SystemExit(f"Fluid anchor mismatch ({s.count(a)}): {a[:90]}")
    s=s.replace(a,b)

dest=root/"com/mdovideo/fluid/FluidViews.kt"
dest.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(Path(__file__).resolve().parents[1]/"design-system/FluidViews.kt",dest)
rep("package com.mdo.torchtest\n","package com.mdo.torchtest\n\nimport com.mdovideo.fluid.FluidViews\nimport android.content.res.ColorStateList\n")
rep("    private fun dp(v: Int)", """    private val fluidBg=0xFF111820.toInt()
    private val fluidCard=0xFF202D39.toInt()
    private val fluidText=0xFFE9EFF5.toInt()
    private val fluidMuted=0xFFB4C0CC.toInt()
    private val fluidAccent=0xFFFFD078.toInt()

    private fun section(title:String,hero:Boolean=false):LinearLayout = LinearLayout(this).apply {
        orientation=LinearLayout.VERTICAL
        background=FluidViews.panel(this@MainActivity,fluidCard,fluidBg,fluidAccent,fluidText,if(hero)24 else 20,hero)
        setPadding(dp(16),dp(16),dp(16),dp(16))
        layoutParams=LinearLayout.LayoutParams(-1,-2).apply { bottomMargin=dp(12) }
        addView(TextView(this@MainActivity).apply {
            text=title; textSize=18f; setTextColor(fluidText); setTypeface(typeface,Typeface.BOLD)
        })
    }

    private fun styleTree(v:android.view.View) {
        when(v) {
            is Button -> FluidViews.button(v,fluidCard,fluidBg,fluidAccent,fluidText,v===toggleBtn)
            is SeekBar -> {
                v.progressTintList=ColorStateList.valueOf(fluidAccent)
                v.thumbTintList=ColorStateList.valueOf(fluidAccent)
                v.progressBackgroundTintList=ColorStateList.valueOf(0xFF46525D.toInt())
            }
            is android.view.ViewGroup -> for(i in 0 until v.childCount) styleTree(v.getChildAt(i))
        }
    }

    private fun dp(v: Int)""")
rep("setPadding(dp(20), dp(32), dp(20), dp(24))","setPadding(dp(16), dp(16), dp(16), dp(24))")
rep("setBackgroundColor(0xFF000000.toInt())","setBackgroundColor(fluidBg)")
rep('text = "Test intensità torcia"\n            textSize = 22f','text = "TorchTest"\n            textSize = 28f')
rep("""        root.addView(TextView(this).apply {
            text = report""","""        root.addView(TextView(this).apply {
            text = "Controllo e diagnostica del flash"
            textSize=14f
            setTextColor(fluidMuted)
            setPadding(0,dp(4),0,dp(16))
        })
        val diagnostics = section("Report dispositivo")
        diagnostics.addView(TextView(this).apply {
            text = report""")
rep("""        root.addView(Button(this).apply {
            text = "COPIA REPORT" """.rstrip(),"""        diagnostics.addView(Button(this).apply {
            text = "Copia report" """.rstrip())
rep("        levelLabel = TextView(this).apply {","        val torch = section(\"Intensità torcia\",true)\n        levelLabel = TextView(this).apply {")
rep("setPadding(0, dp(24), 0, dp(8))","setPadding(0, dp(12), 0, dp(8))")
rep("        root.addView(levelLabel)","        torch.addView(levelLabel)")
rep("        root.addView(seek)","        torch.addView(seek)")
rep("        root.addView(toggleBtn)","        torch.addView(toggleBtn)")
rep("        root.addView(errorLabel)","        torch.addView(errorLabel)\n        root.addView(torch)")
rep("""        root.addView(TextView(this).apply {
            text = "PWM software (flash a on/off veloce)"
            textSize = 18f
            setTextColor(0xFFFFFFFF.toInt())
            setTypeface(typeface, Typeface.BOLD)
            setPadding(0, dp(32), 0, dp(4))
        })""","""        val pwm = section("PWM software")
        pwm.addView(TextView(this).apply {
            text = "Attenzione: luce lampeggiante. Non puntare verso gli occhi; evita il test in presenza di persone sensibili al lampeggio."
            textSize=13f
            setTextColor(fluidMuted)
            setPadding(0,dp(8),0,dp(4))
        })""")
for name in ["dutyLabel","freqLabel","pwmBtn","pwmInfo"]:
    rep("        root.addView("+name+")","        pwm.addView("+name+")")
rep("        root.addView(SeekBar(this).apply {","        pwm.addView(SeekBar(this).apply {",2)
rep("        setContentView(ScrollView(this).apply { addView(root) })","        root.addView(pwm)\n        root.addView(diagnostics)\n        styleTree(root)\n        setContentView(ScrollView(this).apply { setBackgroundColor(fluidBg); isFillViewport=true; addView(root) })")
p.write_text(s)
g=project/"app/build.gradle.kts"
v=g.read_text()
if 'versionCode = 2' not in v or 'versionName = "1.1"' not in v:
    raise SystemExit("Version anchor mismatch")
g.write_text(v.replace('versionCode = 2','versionCode = 3 + (System.getenv("GITHUB_RUN_NUMBER")?.toIntOrNull() ?: 0)').replace('versionName = "1.1"','versionName = "1.2." + (System.getenv("GITHUB_RUN_NUMBER") ?: "0")'))
print("TorchTest Fluid sections applied; hardware control untouched")

# TorchTest had no application icon in the published manifest. Declare the actual
# MDO Fluid launcher asset, also used by the catalog for legacy APKs.
import xml.etree.ElementTree as ET
ns="http://schemas.android.com/apk/res/android"
manifest=project/"app/src/main/AndroidManifest.xml"
ET.register_namespace("android",ns)
tree=ET.parse(manifest)
application=tree.getroot().find("application")
if application is None: raise SystemExit("Missing application manifest")
drawable=project/"app/src/main/res/drawable/torch_icon.xml"
drawable.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(Path(__file__).resolve().parents[1]/"design-system/torch_icon.xml",drawable)
if not application.get("{"+ns+"}icon"):
    application.set("{"+ns+"}icon","@drawable/torch_icon")
    tree.write(manifest,encoding="utf-8",xml_declaration=True)
print("TorchTest launcher icon declared")
