"""Builds samples/arbeidsavtale.docx, a made-up Norwegian employment contract. All people and numbers are fictional."""

from pathlib import Path

from docx import Document

doc = Document()
doc.add_heading("Arbeidsavtale", 0)
doc.add_paragraph("Mellom Fjordlys Energi AS, org.nr. 923 456 783, Kongens gate 4, 0153 Oslo (arbeidsgiver)")
doc.add_paragraph(
    "og Ingrid Solberg, fødselsnummer 24078912345, bosatt Bekkeveien 7B, 5003 Bergen, "
    "telefon 934 56 789, e-post ingrid.solberg@example.no (arbeidstaker)."
)
doc.add_heading("1. Stilling og arbeidssted", 1)
doc.add_paragraph("Arbeidstaker ansettes som senior dataanalytiker fra 1. februar 2027, med arbeidssted på kontoret i Bergen.")
doc.add_heading("2. Lønn", 1)
doc.add_paragraph(
    "Årslønn er kr 780 000, utbetalt den 20. hver måned til konto 1234 56 78903. "
    "Arbeidstaker har oppgitt at hun har diabetes type 1 og trenger fleksible pauser."
)
doc.add_heading("3. Prøvetid og oppsigelse", 1)
doc.add_paragraph("Prøvetiden er seks måneder. Oppsigelsestiden er én måned i prøvetiden og tre måneder deretter.")
doc.add_heading("4. Nærmeste leder", 1)
doc.add_paragraph("Nærmeste leder er Thomas Berg, avdelingsleder for analyse, tlf. 922 11 334.")
doc.add_paragraph("\nOslo, 2. desember 2026\n\n_______________________          _______________________\nFor Fjordlys Energi AS              Ingrid Solberg")

out = Path(__file__).resolve().parent / "samples" / "arbeidsavtale.docx"
doc.save(out)
print(f"Wrote {out}")
