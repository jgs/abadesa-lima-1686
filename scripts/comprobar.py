"""Repite las cuentas del informe. Solo necesita Python 3."""
import csv
import datetime
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
fallos = []


def comprobar(texto, bien):
    print("bien " if bien else "MAL  ", texto)
    if not bien:
        fallos.append(texto)


def leer(nombre):
    with open(RAIZ / "datos" / nombre, encoding="utf-8") as f:
        return list(csv.DictReader(f))


papel = datetime.date(1686, 11, 12)
eleccion = datetime.date(1686, 11, 14)
comprobar("El 14-11-1686 fue jueves, como dice el diario", eleccion.weekday() == 3)
comprobar("El papel se firmó dos días antes de la elección", (eleccion - papel).days == 2)

fechas = {(f["fecha"], f["quien"]): f for f in leer("cronologia.csv")}
mandato = [datetime.date.fromisoformat(d) for d, quien in fechas if len(d) == 10 and not quien]
comprobar("El mandato anterior duró tres años justos", mandato[0].replace(year=mandato[0].year + 3) == mandato[1])
comprobar("Tres años después tocaba el 14-11-1686", mandato[1].replace(year=mandato[1].year + 3) == eleccion)
comprobar("En 1688 no tocaba elegir", (1688 - mandato[1].year) % 3 != 0)

viudas = sum(int(v["abadesas_viudas"]) for v in leer("viudas.csv"))
comprobar(f"El fraile dice 24 viudas, pero enumera {viudas}", viudas == 22)

comprobar("Doña Gregoria tenía unos 62 años al ganar", 1686 - 1640 + 16 == 62)
comprobar("Doña Juana tenía al menos 68 años en 1686", 1686 - 1658 + 40 == 68)
comprobar("Doña Emerenciana tenía unos 60 años en 1686", 1686 - 1643 + 17 == 60)


def llano(texto):
    return re.sub(r"[\s>*()]+", "", texto).lower()


texto = llano((RAIZ / "transcripcion.md").read_text(encoding="utf-8"))
for cita in (
    "sobre si pueda Vna Religiossa no Virgen ser elegida Abadesa",
    "donde la Ley no distingue, ni nosotros deuemos distinguir",
    "mas aptas para el govierno las Viudas que han Governado familias",
    "mejor es no ser Virgen, que ser con la Virginidad arrogante",
    "sino que como fragil tubo Vn tropiesso en el mundo",
    "con ofiçio de Supriora",
    "que antes como mujer imito la Cayda de Magdalena",
    "le han dado muy bien en que mereçer",
    "puede hacerle merçed de que entre en Votos",
    "tambien pudieron Governar aca en la tierra, este es mi pareser",
    "de Nobiembre de 1686",
):
    comprobar(f"El papel dice «{cita}»", llano(cita) in texto)

for md in sorted(RAIZ.glob("*.md")):
    for enlace in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
        if not enlace.startswith("http"):
            if not (RAIZ / enlace.split("?")[0]).exists():
                comprobar(f"Enlace roto en {md.name}: {enlace}", False)

print("Todo cuadra." if not fallos else f"{len(fallos)} fallos.")
sys.exit(bool(fallos))
