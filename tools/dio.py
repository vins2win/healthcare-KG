"""Minimal draw.io (mxGraph) builder producing editable .drawio files."""
from xml.sax.saxutils import escape

PAL = {
    "l1": ("#DAE8FC", "#6C8EBF"),
    "l2": ("#D5E8D4", "#82B366"),
    "l3": ("#FFE6CC", "#D79B00"),
    "l4": ("#E1D5E7", "#9673A6"),
    "l5": ("#F8CECC", "#B85450"),
    "n": ("#F5F5F5", "#666666"),
    "w": ("#FFFFFF", "#666666"),
    "y": ("#FFF2CC", "#D6B656"),
    "nv": ("#1F3864", "#1F3864"),
    "g": ("#E9F5D3", "#76B900"),  # NVIDIA-ish green
}


class D:
    def __init__(self, name, w=1400, h=800, title=None):
        self.name, self.w, self.h = name, w, h
        self.cells, self.n = [], 2
        if title:
            self.text(20, 10, w - 40, 36, f"<b>{title}</b>", size=20, align="left")

    def _id(self, i=None):
        if i:
            return i
        self.n += 1
        return f"c{self.n}"

    def box(self, i, x, y, w, h, label, kind="n", size=12, shape="rounded=1", bold=False, font=None, extra=""):
        fill, stroke = PAL[kind]
        fc = font or ("#FFFFFF" if kind == "nv" else "#000000")
        lab = f"<b>{label}</b>" if bold else label
        st = (f"{shape};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
              f"fontColor={fc};fontSize={size};arcSize=8;{extra}")
        self.cells.append(("v", i, x, y, w, h, lab, st, None))
        return i

    def group(self, i, x, y, w, h, label, kind="n", size=13, dashed=True):
        fill, stroke = PAL[kind]
        st = (f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
              f"verticalAlign=top;align=left;spacingLeft=8;spacingTop=4;fontSize={size};fontStyle=1;"
              f"arcSize=3;{'dashed=1;' if dashed else ''}opacity=60;")
        self.cells.insert(0, ("v", i, x, y, w, h, label, st, None))
        return i

    def text(self, x, y, w, h, label, size=12, align="center", color="#000000"):
        st = (f"text;html=1;whiteSpace=wrap;align={align};verticalAlign=middle;fontSize={size};"
              f"fontColor={color};")
        self.cells.append(("v", self._id(), x, y, w, h, label, st, None))

    def cyl(self, i, x, y, w, h, label, kind="n", size=12):
        return self.box(i, x, y, w, h, label, kind, size,
                        shape="shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=10")

    def edge(self, s, t, label="", dashed=False, color="#444444", exit=None, entry=None,
             arrow="block", width=1.5, curved=False, both=False, size=11):
        st = (f"edgeStyle={'orthogonalEdgeStyle' if not curved else 'none'};rounded=1;html=1;"
              f"endArrow={arrow};endFill=1;strokeColor={color};strokeWidth={width};fontSize={size};"
              f"labelBackgroundColor=#FFFFFF;")
        if both:
            st += "startArrow=block;startFill=1;"
        if dashed:
            st += "dashed=1;"
        sides = {"r": (1, 0.5), "l": (0, 0.5), "t": (0.5, 0), "b": (0.5, 1)}
        if exit:
            ex, ey = sides[exit] if isinstance(exit, str) else exit
            st += f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
        if entry:
            nx, ny = sides[entry] if isinstance(entry, str) else entry
            st += f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;"
        self.cells.append(("e", self._id(), s, t, label, st))

    def xml(self):
        out = [f'<mxfile host="drawio"><diagram name="{escape(self.name)}" id="{self.name}">'
               f'<mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" guides="1" '
               f'page="1" pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0">'
               '<root><mxCell id="0"/><mxCell id="1" parent="0"/>']
        for c in self.cells:
            if c[0] == "v":
                _, i, x, y, w, h, lab, st, _ = c
                out.append(f'<mxCell id="{i}" value="{escape(lab, {chr(34): "&quot;"})}" style="{st}" '
                           f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" '
                           f'height="{h}" as="geometry"/></mxCell>')
            else:
                _, i, s, t, lab, st = c
                out.append(f'<mxCell id="{i}" value="{escape(lab, {chr(34): "&quot;"})}" style="{st}" '
                           f'edge="1" parent="1" source="{s}" target="{t}">'
                           '<mxGeometry relative="1" as="geometry"/></mxCell>')
        out.append("</root></mxGraphModel></diagram></mxfile>")
        return "".join(out)

    def save(self, folder="../diagrams"):
        with open(f"{folder}/{self.name}.drawio", "w") as f:
            f.write(self.xml())
