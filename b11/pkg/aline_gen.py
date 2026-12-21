# one arterial beat per 60-unit tile (end-diastole at both edges, y=42): sharp upstroke, rounded systolic peak,
# dicrotic notch about a third of the way down, small dicrotic wave, then a slow diastolic runoff
d='M-1 42.3L1.2 42C2.6 41.6 4.6 12 6.4 9.2C7.6 7.2 10.2 7 11.8 9.6L21.6 26.4L23.4 23.6C24.4 22.4 26.6 22.6 28.6 24.4C36 30.6 48 38.8 61 42.5'
svg="<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 50'><path d='%s' fill='none' stroke='#fff' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/></svg>"%d
u=svg.replace('<','%3C').replace('>','%3E').replace('#','%23')
u2=u.replace("stroke-width='1.7'","stroke-width='3.2'")   # small tile: the same on-screen line weight
css='''
/* IP1 Home "Start reading" card (Hanniel Dec 21): an arterial line waveform instead of the ECG strip. Each beat has a sharp
   upstroke, a rounded systolic peak, a dicrotic notch and a slow diastolic runoff (one tile per beat, repeated, so beats keep
   their shape: 60 x 50 px on phones so it stays clear of the text, 66 x 55 px on tablets). Length: 3 beats on phones, 5 on wider cards (tablets). It sits on the right, centered top
   to bottom, and runs off the card edge like a monitor trace. Crisp, thin, brighter line (Hanniel "More crisp" 17:45Z). Fades: in from the left over its first 24 percent, so it never
   meets the text with a hard end, and out over the last 8 percent at the edge. Static: no motion on Home. */
:root:not([data-theme="lowvision"]) .home .gostart.hero::after { right: 0; top: 50%; bottom: auto; margin-top: -25px; width: 180px; height: 50px; opacity: .66;
  background: url("data:image/svg+xml,SVGURI") repeat-x right center / 60px 50px;
  -webkit-mask-image: linear-gradient(to right, transparent 0, #000 24%, #000 92%, transparent 100%); mask-image: linear-gradient(to right, transparent 0, #000 24%, #000 92%, transparent 100%); }
@media (min-width: 600px) { :root:not([data-theme="lowvision"]) .home .gostart.hero::after { width: 330px; height: 55px; margin-top: -27.5px; background-size: 66px 55px; } }
/* Continue reading card (title, progress bar): the trace moves up beside the short "Continue reading" label and gets smaller,
   so it never runs behind a long chapter title or the progress bar (found on the Mac check, Dec 21) */
:root:not([data-theme="lowvision"]) .home .gostart.hero[data-act="resume"]::after { top: 6px; margin-top: 0; width: 93px; height: 26px; background-image: url("data:image/svg+xml,SVGSMALL"); background-size: 31px 26px; }
@media (min-width: 600px) { :root:not([data-theme="lowvision"]) .home .gostart.hero[data-act="resume"]::after { top: 6px; margin-top: 0; width: 155px; height: 26px; background-image: url("data:image/svg+xml,SVGSMALL"); background-size: 31px 26px; } }
'''.replace('SVGSMALL',u2).replace('SVGURI',u)
open('/root/ip/w/pkg/art.css','w').write(css)
