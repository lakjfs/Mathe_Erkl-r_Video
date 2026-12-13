"""
Erklärvideo: Tangentengleichung und Steigungswinkel
8 Szenen, jede ist eine eigene Klasse. Weiter geht es jeweils per Tastendruck
(self.next_slide()), das Timing muss also nicht perfekt sein.

Rendern (alle Szenen, niedrige Qualität zum Testen):
    manim -ql -a erklaervideo.py
Rendern (hohe Qualität):
    manim -qh -a erklaervideo.py
Abspielen (alle Szenen nacheinander, Vollbild):
    manim-slides present Szene1Einstieg Szene2Sekante Szene3Tangentengleichung \
        Szene4Steigungswinkel Szene5NegativeSteigung Szene6Rueckwaerts Szene7Uebung Szene8Zusammenfassung -F
"""
from manim import *
import numpy as np
from manim_slides import Slide

# =====================================================
#  EINSTELLUNGEN (hier könnt ihr Farben und Größen ändern)
# =====================================================
FARBE_KURVE = BLUE
FARBE_TANGENTE = YELLOW
FARBE_SEKANTE = ORANGE
FARBE_WINKEL = RED
FARBE_HILFE = GREY_B
FARBE_PUNKT = WHITE
MAX_BREITE_RECHTS = 6.3   # maximale Breite der Formeln im rechten Bereich
SCHRIFT_TITEL = 38


# =====================================================
#  HILFSFUNKTIONEN
# =====================================================
def titel_text(s):
    return Text(s, font_size=SCHRIFT_TITEL).to_edge(UP, buff=0.35)


def passend(mob, breite=MAX_BREITE_RECHTS):
    """Skaliert ein Objekt herunter, falls es zu breit ist."""
    if mob.width > breite:
        mob.scale_to_fit_width(breite)
    return mob


def formel(tex, farbe=WHITE, skala=0.8):
    return passend(MathTex(tex, color=farbe).scale(skala))


def schritt(ueberschrift, tex, farbe=WHITE, skala=0.75):
    """Kleine graue Überschrift mit Formel darunter."""
    kopf = Text(ueberschrift, font_size=22, color=FARBE_HILFE)
    gl = formel(tex, farbe, skala)
    return VGroup(kopf, gl).arrange(DOWN, aligned_edge=LEFT, buff=0.1)


def rechts_platzieren(gruppe, y=-0.3):
    gruppe.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    gruppe.to_edge(RIGHT, buff=0.5)
    gruppe.set_y(y)
    return gruppe


def achsen_frei(x_range, y_range, breite, hoehe):
    return Axes(
        x_range=x_range, y_range=y_range,
        x_length=breite, y_length=hoehe,
        axis_config={"include_numbers": True, "font_size": 20, "tip_width": 0.18, "tip_height": 0.18},
    )


def achsen_gleich(x_range, y_range, groesse=5.6):
    """Achsen mit gleicher Einheitslänge auf x und y (wichtig für Winkel!)."""
    xs = x_range[1] - x_range[0]
    ys = y_range[1] - y_range[0]
    einheit = groesse / max(xs, ys)
    return achsen_frei(
        [x_range[0], x_range[1], 1], [y_range[0], y_range[1], 1],
        xs * einheit, ys * einheit,
    )


def links_platzieren(ax):
    ax.to_edge(LEFT, buff=0.7).shift(DOWN * 0.4)
    return ax


def tangente(ax, m, x0, y0, x_von, x_bis, farbe=FARBE_TANGENTE):
    return ax.plot(lambda x: m * (x - x0) + y0, x_range=[x_von, x_bis], color=farbe)


def winkel_bogen(ax, nx, start, ende, radius=0.7, farbe=FARBE_WINKEL):
    """Bogen um den Punkt (nx | 0) von Winkel 'start' bis 'ende' (im Bogenmaß)."""
    return Arc(radius=radius, start_angle=start, angle=ende - start,
               arc_center=ax.c2p(nx, 0), color=farbe)


def winkel_beschriftung(ax, nx, start, ende, tex, radius=0.7, farbe=FARBE_WINKEL, skala=0.8, abstand=None):
    mitte = (start + ende) / 2
    d = radius + 0.4 if abstand is None else abstand
    pos = ax.c2p(nx, 0) + d * np.array([np.cos(mitte), np.sin(mitte), 0])
    return MathTex(tex, color=farbe).scale(skala).move_to(pos)


def kasten(mob, farbe=FARBE_TANGENTE, buff=0.1):
    return SurroundingRectangle(mob, color=farbe, buff=buff, corner_radius=0.15)


def komma(zahl, stellen=2):
    """Zahl mit deutschem Dezimalkomma als Text."""
    return f"{zahl:.{stellen}f}".replace(".", ",")


# =====================================================
#  SZENE 1: Einstieg
# =====================================================
class Szene1Einstieg(Slide):
    def construct(self):
        titel = Text("Tangentengleichung und Steigungswinkel", font_size=44)
        untertitel = Text("Ein Erklärvideo", font_size=28, color=FARBE_HILFE).next_to(titel, DOWN, buff=0.4)
        self.play(Write(titel))
        self.play(FadeIn(untertitel))
        self.next_slide()

        self.play(FadeOut(titel), FadeOut(untertitel))
        ax = achsen_frei([-3, 3, 1], [0, 9, 2], 9, 5.2).shift(DOWN * 0.5)
        kurve = ax.plot(lambda x: x**2, x_range=[-3, 3], color=FARBE_KURVE)
        kurve_label = MathTex("f(x)=x^2", color=FARBE_KURVE).move_to(ax.c2p(-1.5, 7))
        self.play(Create(ax), run_time=1.5)
        self.play(Create(kurve), Write(kurve_label))
        self.next_slide()

        x = ValueTracker(-2)
        punkt = always_redraw(
            lambda: Dot(ax.c2p(x.get_value(), x.get_value() ** 2), color=FARBE_PUNKT)
        )
        frage = Text("Wie steil ist die Kurve genau in diesem Punkt?", font_size=34).to_edge(UP, buff=0.5)
        self.play(FadeIn(punkt), Write(frage))
        self.play(x.animate.set_value(1), run_time=3)
        self.next_slide()

        def tangenten_linie():
            x0 = x.get_value()
            m = 2 * x0
            y0 = x0**2
            return Line(ax.c2p(x0 - 1, y0 - m), ax.c2p(x0 + 1, y0 + m), color=FARBE_TANGENTE)

        tang = always_redraw(tangenten_linie)
        tang_label = Text("Tangente", font_size=28, color=FARBE_TANGENTE).move_to(ax.c2p(0.9, 7))
        self.play(FadeOut(frage))
        self.play(FadeIn(tang), FadeIn(tang_label))
        self.next_slide()

        self.play(x.animate.set_value(-2), run_time=3)
        self.play(x.animate.set_value(2), run_time=3)
        self.next_slide()

        merksatz = Text("Die Tangente zeigt die Steigung der Kurve in einem Punkt.", font_size=30).to_edge(UP, buff=0.5)
        self.play(Write(merksatz))
        self.wait(1)


# =====================================================
#  SZENE 2: Von der Sekante zur Tangente
# =====================================================
class Szene2Sekante(Slide):
    def construct(self):
        titel = titel_text("Von der Sekante zur Tangente")
        ax = achsen_frei([0, 4, 1], [0, 9, 2], 6.0, 5.2).to_edge(LEFT, buff=0.7).shift(DOWN * 0.4)
        kurve = ax.plot(lambda x: x**2, x_range=[0, 3], color=FARBE_KURVE)
        x0 = 1
        h = ValueTracker(1.6)

        P = Dot(ax.c2p(x0, x0**2), color=FARBE_PUNKT)
        P_label = Text("P", font_size=26).next_to(P, UL, buff=0.1)
        Q = always_redraw(
            lambda: Dot(ax.c2p(x0 + h.get_value(), (x0 + h.get_value()) ** 2), color=FARBE_WINKEL)
        )
        Q_label = always_redraw(
            lambda: Text("Q", font_size=26, color=FARBE_WINKEL).next_to(Q, DR, buff=0.05)
        )

        def sekante():
            hh = h.get_value()
            s = 2 * x0 + hh                      # Steigung der Sekante
            x_von = x0 - 0.25
            x_bis = x0 + max(hh, 1.2) + 0.2
            return Line(
                ax.c2p(x_von, x0**2 + s * (x_von - x0)),
                ax.c2p(x_bis, x0**2 + s * (x_bis - x0)),
                color=FARBE_SEKANTE,
            )

        sek = always_redraw(sekante)

        self.play(Write(titel))
        self.play(Create(ax), run_time=1.2)
        self.play(Create(kurve), FadeIn(P), FadeIn(P_label))
        self.next_slide()

        self.play(FadeIn(Q), FadeIn(Q_label), FadeIn(sek))
        sek_text = Text("Sekante durch P und Q", font_size=26, color=FARBE_SEKANTE).move_to(RIGHT * 3.6 + UP * 2.6)
        self.play(Write(sek_text))
        self.next_slide()

        f_sek = formel(r"m_{\text{Sekante}}=\frac{f(x_0+h)-f(x_0)}{h}").move_to(RIGHT * 3.6 + UP * 1.6)
        self.play(Write(f_sek))
        self.next_slide()

        h_text = always_redraw(
            lambda: Text(f"h = {komma(h.get_value())}", font_size=28).move_to(RIGHT * 3.6 + UP * 0.5)
        )
        m_text = always_redraw(
            lambda: Text(
                f"Steigung der Sekante: {komma(2 * x0 + h.get_value())}", font_size=28, color=FARBE_SEKANTE
            ).move_to(RIGHT * 3.6 + DOWN * 0.1)
        )
        self.play(FadeIn(h_text), FadeIn(m_text))
        self.play(h.animate.set_value(0.8), run_time=2.5)
        self.next_slide()
        self.play(h.animate.set_value(0.3), run_time=2.5)
        self.next_slide()
        self.play(h.animate.set_value(0.01), run_time=2.5)
        self.next_slide()

        grenzwert = formel(r"f'(x_0)=\lim_{h\to 0}\frac{f(x_0+h)-f(x_0)}{h}").move_to(RIGHT * 3.6 + DOWN * 1.2)
        self.play(Write(grenzwert))
        self.next_slide()

        tang = tangente(ax, 2, x0, x0**2, 0.6, 2.4)
        self.play(FadeOut(sek), FadeOut(Q), FadeOut(Q_label), FadeIn(tang))
        merk = formel(r"m=f'(x_0)", FARBE_TANGENTE, 1.0).move_to(RIGHT * 3.6 + DOWN * 2.4)
        self.play(Write(merk), Create(kasten(merk)))
        self.next_slide()

        bsp = formel(r"f(x)=x^2\;\Rightarrow\;f'(x)=2x\;\Rightarrow\;f'(1)=2").move_to(RIGHT * 3.6 + DOWN * 3.3)
        self.play(Write(bsp))
        self.wait(1)


# =====================================================
#  SZENE 3: Tangentengleichung aufstellen (Beispiel 1)
# =====================================================
class Szene3Tangentengleichung(Slide):
    def construct(self):
        titel = titel_text("Beispiel 1: Tangentengleichung aufstellen")
        ax = links_platzieren(achsen_gleich([-1, 5], [-1, 5]))
        kurve = ax.plot(lambda x: x**2, x_range=[-1, 2.2], color=FARBE_KURVE)
        kurve_label = MathTex("f(x)=x^2", color=FARBE_KURVE).scale(0.8).move_to(ax.c2p(3.6, 2.5))
        P = Dot(ax.c2p(2, 4), color=FARBE_PUNKT)
        P_label = MathTex(r"P(2\,|\,4)").scale(0.7).next_to(P, LEFT, buff=0.25)
        t_linie = tangente(ax, 4, 2, 4, 0.75, 2.25)

        k_formel = formel(r"t(x)=f'(x_0)\cdot(x-x_0)+f(x_0)", FARBE_TANGENTE)
        k_bsp = formel(r"f(x)=x^2,\quad x_0=2")
        s1 = schritt("1. Ableitung bilden", r"f'(x)=2x")
        s2 = schritt("2. Steigung berechnen", r"m=f'(2)=2\cdot 2=4")
        s3 = schritt("3. Berührpunkt bestimmen", r"f(2)=2^2=4\;\Rightarrow\;P(2\,|\,4)")
        s4 = schritt("4. Alles einsetzen", r"t(x)=4\cdot(x-2)+4=4x-4", FARBE_TANGENTE)
        rechts_platzieren(VGroup(k_formel, k_bsp, s1, s2, s3, s4), y=-0.35)

        self.play(Write(titel))
        self.play(Create(ax), run_time=1.2)
        self.play(Create(kurve), Write(kurve_label))
        self.play(Write(k_formel))
        self.next_slide()

        self.play(Write(k_bsp), FadeIn(P))
        self.next_slide()

        self.play(FadeIn(s1))
        self.next_slide()

        self.play(FadeIn(s2))
        self.next_slide()

        self.play(FadeIn(s3), FadeIn(P_label))
        self.next_slide()

        self.play(FadeIn(s4), Create(t_linie))
        self.play(Create(kasten(s4)))
        self.next_slide()
        self.wait(0.5)


# =====================================================
#  SZENE 4: Steigungswinkel
# =====================================================
class Szene4Steigungswinkel(Slide):
    def construct(self):
        titel = titel_text("Der Steigungswinkel α")
        ax = links_platzieren(achsen_gleich([-1, 5], [-1, 5]))
        kurve = ax.plot(lambda x: x**2, x_range=[-1, 2.2], color=FARBE_KURVE)
        t_linie = tangente(ax, 4, 2, 4, 0.85, 2.25)
        P = Dot(ax.c2p(2, 4), color=FARBE_PUNKT)
        N = ax.c2p(1, 0)      # Schnittpunkt der Tangente mit der x-Achse
        A = ax.c2p(2, 0)
        Pp = ax.c2p(2, 4)

        waagerecht = DashedLine(N, A, color=FARBE_HILFE)
        senkrecht = DashedLine(A, Pp, color=FARBE_HILFE)
        b_x = Brace(Line(N, A), DOWN, buff=0.4)
        b_x_text = b_x.get_tex(r"\Delta x=1").scale(0.6)
        b_y = Brace(Line(A, Pp), RIGHT, buff=0.1)
        b_y_text = b_y.get_tex(r"\Delta y=4").scale(0.6)

        alpha = np.arctan(4)
        bogen = winkel_bogen(ax, 1, 0, alpha, radius=0.7)
        alpha_label = winkel_beschriftung(ax, 1, 0, alpha, r"\alpha", radius=0.7, abstand=0.45)

        g1 = schritt("Steigung im Steigungsdreieck", r"m=\frac{\Delta y}{\Delta x}=\frac{4}{1}=4")
        g2 = schritt("Zusammenhang mit dem Winkel", r"\tan(\alpha)=\frac{\Delta y}{\Delta x}=m", FARBE_WINKEL)
        g3 = schritt("Nach α umstellen", r"\alpha=\arctan(m)")
        g4 = schritt("Ergebnis", r"\alpha=\arctan(4)\approx 75{,}96^\circ", FARBE_WINKEL)
        hinweis = Text("Taschenrechner auf Grad (DEG) stellen!", font_size=24, color=ORANGE)
        rechts_platzieren(VGroup(g1, g2, g3, g4, hinweis), y=-0.3)

        self.play(Write(titel))
        self.play(Create(ax), Create(kurve), run_time=1.5)
        self.play(Create(t_linie), FadeIn(P))
        self.next_slide()

        self.play(Create(waagerecht), Create(senkrecht))
        self.play(GrowFromCenter(b_x), Write(b_x_text), GrowFromCenter(b_y), Write(b_y_text))
        self.next_slide()

        self.play(FadeIn(g1))
        self.next_slide()

        self.play(Create(bogen), Write(alpha_label))
        self.play(FadeIn(g2))
        self.next_slide()

        self.play(FadeIn(g3))
        self.next_slide()

        self.play(FadeIn(g4))
        self.play(Create(kasten(g4, FARBE_WINKEL)))
        self.next_slide()

        self.play(Write(hinweis))
        self.wait(1)


# =====================================================
#  SZENE 5: Stolperfalle negative Steigung (Beispiel 2)
# =====================================================
class Szene5NegativeSteigung(Slide):
    def construct(self):
        titel = titel_text("Beispiel 2: Negative Steigung")
        ax = links_platzieren(achsen_gleich([-3, 3], [-2, 4]))
        kurve = ax.plot(lambda x: x**2, x_range=[-2, 2], color=FARBE_KURVE)
        kurve_label = MathTex("f(x)=x^2", color=FARBE_KURVE).scale(0.8).move_to(ax.c2p(2.1, 0.6))
        P = Dot(ax.c2p(-1, 1), color=FARBE_PUNKT)
        P_label = MathTex(r"P(-1\,|\,1)").scale(0.7).next_to(P, RIGHT, buff=0.2)
        t_linie = tangente(ax, -2, -1, 1, -2.5, 0.5)

        # Teil A: Tangente aufstellen
        a_bsp = formel(r"f(x)=x^2,\quad x_0=-1")
        a1 = schritt("1. Ableitung bilden", r"f'(x)=2x")
        a2 = schritt("2. Steigung berechnen", r"m=f'(-1)=2\cdot(-1)=-2")
        a3 = schritt("3. Berührpunkt bestimmen", r"f(-1)=(-1)^2=1\;\Rightarrow\;P(-1\,|\,1)")
        a4 = schritt("4. Alles einsetzen", r"t(x)=-2\cdot(x-(-1))+1=-2x-1", FARBE_TANGENTE)
        teil_a = rechts_platzieren(VGroup(a_bsp, a1, a2, a3, a4), y=-0.2)

        # Teil B: Winkel
        alpha_rechner = np.arctan(-2)            # etwa -63,43 Grad
        beta = np.arctan(2)                      # etwa 63,43 Grad
        alpha = PI - beta                        # etwa 116,57 Grad
        nx = -0.5                                # Schnittpunkt der Tangente mit der x-Achse

        b1 = schritt("Taschenrechner liefert", r"\arctan(-2)\approx -63{,}43^\circ", ORANGE)
        b1_hinweis = Text("Das ist nicht der Steigungswinkel!", font_size=24, color=ORANGE)
        b2 = schritt("Richtig: Ergänzung zu 180°", r"\alpha=180^\circ-63{,}43^\circ=116{,}57^\circ", FARBE_WINKEL)
        b3 = schritt("Merkregel", r"\alpha=\arctan(m)+180^\circ\quad\text{für } m<0", FARBE_WINKEL)
        sonder1 = Text("Waagerechte Gerade (m = 0): α = 0°", font_size=24)
        sonder2 = Text("Senkrechte Gerade: α = 90°, aber kein m", font_size=24)
        teil_b = rechts_platzieren(VGroup(b1, b1_hinweis, b2, b3, sonder1, sonder2), y=-0.2)

        bogen_rechner = winkel_bogen(ax, nx, 0, alpha_rechner, radius=0.7, farbe=ORANGE)
        label_rechner = winkel_beschriftung(ax, nx, 0, alpha_rechner, r"-63{,}43^\circ", radius=0.7,
                                            farbe=ORANGE, skala=0.55)
        bogen_alpha = winkel_bogen(ax, nx, 0, alpha, radius=0.7, farbe=FARBE_WINKEL)
        label_alpha = winkel_beschriftung(ax, nx, 0, alpha, r"\alpha", radius=0.7, abstand=0.4)
        bogen_beta = winkel_bogen(ax, nx, alpha, PI, radius=0.95, farbe=GREEN)
        label_beta = winkel_beschriftung(ax, nx, alpha, PI, r"63{,}43^\circ", radius=0.95,
                                         farbe=GREEN, skala=0.55)

        self.play(Write(titel))
        self.play(Create(ax), Create(kurve), Write(kurve_label), run_time=1.5)
        self.play(Write(a_bsp), FadeIn(P))
        self.next_slide()

        self.play(FadeIn(a1))
        self.next_slide()
        self.play(FadeIn(a2))
        self.next_slide()
        self.play(FadeIn(a3), FadeIn(P_label))
        self.next_slide()
        kasten_a = kasten(a4)
        self.play(FadeIn(a4), Create(t_linie))
        self.play(Create(kasten_a))
        self.next_slide()

        # Jetzt der Winkel
        self.play(FadeOut(teil_a), FadeOut(kasten_a), FadeOut(P_label))
        self.play(FadeIn(b1), Create(bogen_rechner), Write(label_rechner))
        self.play(Write(b1_hinweis))
        self.next_slide()

        self.play(FadeOut(bogen_rechner), FadeOut(label_rechner))
        self.play(Create(bogen_alpha), Write(label_alpha))
        self.play(Create(bogen_beta), Write(label_beta))
        self.play(FadeIn(b2))
        self.next_slide()

        self.play(FadeIn(b3))
        self.play(Create(kasten(b3, FARBE_WINKEL)))
        self.next_slide()

        self.play(Write(sonder1))
        self.play(Write(sonder2))
        self.wait(1)


# =====================================================
#  SZENE 6: Rückwärts, der Winkel ist gegeben
# =====================================================
class Szene6Rueckwaerts(Slide):
    def construct(self):
        titel = titel_text("Beispiel 3: Der Winkel ist gegeben")
        ax = links_platzieren(achsen_gleich([-1, 3], [-1, 3]))
        kurve = ax.plot(lambda x: x**2, x_range=[-1, 1.7], color=FARBE_KURVE)
        kurve_label = MathTex("f(x)=x^2", color=FARBE_KURVE).scale(0.8).move_to(ax.c2p(-0.2, 2.6))
        P = Dot(ax.c2p(0.5, 0.25), color=FARBE_PUNKT)
        P_label = MathTex(r"P").scale(0.8).next_to(P, UL, buff=0.15)
        t_linie = tangente(ax, 1, 0.5, 0.25, -0.75, 3)
        bogen = winkel_bogen(ax, 0.25, 0, PI / 4, radius=0.7)
        alpha_label = winkel_beschriftung(ax, 0.25, 0, PI / 4, r"45^\circ", radius=0.7)

        aufgabe = VGroup(
            Text("Gesucht: Tangente an f(x) = x²", font_size=26),
            Text("mit dem Steigungswinkel α = 45°", font_size=26),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        s1 = schritt("1. Steigung aus dem Winkel", r"m=\tan(45^\circ)=1", FARBE_WINKEL)
        s2 = schritt("2. Berührstelle finden", r"f'(x_0)=2x_0=1\;\Rightarrow\;x_0=0{,}5")
        s3 = schritt("3. Berührpunkt bestimmen", r"f(0{,}5)=0{,}25\;\Rightarrow\;P(0{,}5\,|\,0{,}25)")
        s4 = schritt("4. Alles einsetzen", r"t(x)=1\cdot(x-0{,}5)+0{,}25=x-0{,}25", FARBE_TANGENTE)
        rechts_platzieren(VGroup(aufgabe, s1, s2, s3, s4), y=-0.3)

        self.play(Write(titel))
        self.play(Create(ax), Create(kurve), Write(kurve_label), run_time=1.5)
        self.play(Write(aufgabe))
        self.next_slide()

        self.play(FadeIn(s1), Create(bogen), Write(alpha_label))
        self.next_slide()

        self.play(FadeIn(s2))
        self.next_slide()

        self.play(FadeIn(s3), FadeIn(P), FadeIn(P_label))
        self.next_slide()

        self.play(FadeIn(s4), Create(t_linie))
        self.play(Create(kasten(s4)))
        self.next_slide()
        self.wait(0.5)


# =====================================================
#  SZENE 7: Übungsaufgabe
# =====================================================
class Szene7Uebung(Slide):
    def construct(self):
        titel = titel_text("Übungsamanim -qh -a scene.py" \
        "ufgabe")
        ax = links_platzieren(achsen_gleich([-1, 3], [-1, 3]))
        kurve = ax.plot(lambda x: x**3, x_range=[-1, 1.44], color=FARBE_KURVE)
        kurve_label = MathTex("f(x)=x^3", color=FARBE_KURVE).scale(0.8).move_to(ax.c2p(2.2, 0.8))
        P = Dot(ax.c2p(1, 1), color=FARBE_PUNKT)
        t_linie = tangente(ax, 3, 1, 1, 0.35, 1.65)
        alpha = np.arctan(3)
        nx = 2 / 3
        bogen = winkel_bogen(ax, nx, 0, alpha, radius=0.7)
        alpha_label = winkel_beschriftung(ax, nx, 0, alpha, r"\alpha", radius=0.7)

        aufgabe = VGroup(
            formel(r"f(x)=x^3,\quad x_0=1"),
            Text("Gesucht: a) Tangentengleichung", font_size=26),
            Text("b) Steigungswinkel α", font_size=26),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        hinweis = Text("Pausiere das Video und rechne selbst!", font_size=26, color=ORANGE)
        l1 = formel(r"\text{a)}\;f'(x)=3x^2\;\Rightarrow\;m=f'(1)=3", skala=0.75)
        l2 = formel(r"f(1)=1\;\Rightarrow\;P(1\,|\,1)", skala=0.75)
        l3 = formel(r"t(x)=3\cdot(x-1)+1=3x-2", FARBE_TANGENTE, 0.75)
        l4 = formel(r"\text{b)}\;\alpha=\arctan(3)\approx 71{,}57^\circ", FARBE_WINKEL, 0.75)
        rechts_platzieren(VGroup(aufgabe, hinweis, l1, l2, l3, l4), y=-0.3)
        for zeile in (l1, l2, l3, l4):
            zeile.shift(DOWN * 0.1)

        self.play(Write(titel))
        self.play(Create(ax), Create(kurve), Write(kurve_label), run_time=1.5)
        self.play(Write(aufgabe), FadeIn(P))
        self.play(Write(hinweis))
        self.next_slide()          # hier können alle in Ruhe rechnen

        self.play(FadeOut(hinweis))
        self.play(FadeIn(l1))
        self.next_slide()
        self.play(FadeIn(l2))
        self.next_slide()
        self.play(FadeIn(l3), Create(t_linie))
        self.next_slide()
        self.play(FadeIn(l4), Create(bogen), Write(alpha_label))
        self.play(Create(kasten(l3, buff=0.06)), Create(kasten(l4, FARBE_WINKEL, buff=0.06)))
        self.next_slide()
        self.wait(0.5)


# =====================================================
#  SZENE 8: Zusammenfassung
# =====================================================
class Szene8Zusammenfassung(Slide):
    def construct(self):
        titel = titel_text("Zusammenfassung")

        def box(ueber, tex, farbe):
            kopf = Text(ueber, font_size=26, color=FARBE_HILFE)
            gl = formel(tex, farbe, 0.9)
            g = VGroup(kopf, gl).arrange(DOWN, buff=0.15)
            return VGroup(g, SurroundingRectangle(g, color=farbe, buff=0.25, corner_radius=0.2))

        b1 = box("Steigung der Tangente", r"m=f'(x_0)", FARBE_TANGENTE)
        b2 = box("Tangentengleichung", r"t(x)=f'(x_0)\cdot(x-x_0)+f(x_0)", FARBE_TANGENTE)
        b3 = box("Steigungswinkel", r"\alpha=\arctan(m)\qquad(\text{bei } m<0:\;+180^\circ)", FARBE_WINKEL)
        alle = VGroup(b1, b2, b3).arrange(DOWN, buff=0.4).next_to(titel, DOWN, buff=0.5)

        self.play(Write(titel))
        self.next_slide()
        self.play(FadeIn(b1))
        self.next_slide()
        self.play(FadeIn(b2))
        self.next_slide()
        self.play(FadeIn(b3))
        self.next_slide()

        self.play(FadeOut(alle), FadeOut(titel))
        ende = Text("Danke fürs Zuschauen!", font_size=48)
        self.play(Write(ende))
        self.wait(1.5)