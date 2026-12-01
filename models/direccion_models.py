from utils.formateadores import capitalizar_texto


class Direccion:
    def __init__(self, calle="", numero="", piso="", puerta="", escalera="", cp="", provincia=""):
        self.calle = capitalizar_texto(calle)
        self.numero = str(numero).strip() if numero else ""
        self.piso = str(piso).strip() if piso else ""
        self.puerta = str(puerta).strip() if puerta else ""
        self.escalera = str(escalera).strip() if escalera else ""
        self.cp = str(cp).strip() if cp else ""
        self.provincia = capitalizar_texto(provincia)

    def to_dict(self):
        return {
            "calle": self.calle,
            "numero": self.numero,
            "piso": self.piso,
            "puerta": self.puerta,
            "escalera": self.escalera,
            "cp": self.cp,
            "provincia": self.provincia,
        }

    @classmethod
    def from_dict(cls, datos):
        datos = datos or {}
        return cls(
            datos.get("calle") or "",
            datos.get("numero") or "",
            datos.get("piso") or "",
            datos.get("puerta") or "",
            datos.get("escalera") or "",
            datos.get("cp") or "",
            datos.get("provincia") or "",
        )
