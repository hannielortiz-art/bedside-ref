# IP1 text edits (exact, each must occur once). Also applied to the built index.html by build_b11.py.
TXT_JS = [
    ("const row = document.getElementById('hapRow'); if (row) row.hidden = false;",
     "const row = document.getElementById('hapRow'); if (row && !(/iPad/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1))) row.hidden = false;   // IP1: iPads have no haptics"),
]
TXT_SHELL = [
    ("Your iPhone&rsquo;s text size setting also counts.", "Your iPhone or iPad text size setting also counts."),
    ("at the bottom of the screen on phones, within reach of your thumb", "at the bottom of the screen on phones and tablets, within reach of your thumb"),
]
