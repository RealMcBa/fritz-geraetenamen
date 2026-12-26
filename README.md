# FRITZ!Box Gerätenamen

Benennt Netzwerkgeräte direkt in der FRITZ!Box um. Nutzt die Verbindung der
eingerichteten Home-Assistant-Integration „FRITZ!Box Tools“, es werden keine
eigenen Zugangsdaten gespeichert.

Aktion `fritz_names.set_name`:

```yaml
action: fritz_names.set_name
data:
  mac: "AA:BB:CC:DD:EE:FF"
  name: Wohnzimmer-Lampe
```

Erlaubt sind Buchstaben, Ziffern und Bindestriche. Die Antwort enthält den alten
und den neuen Namen.
