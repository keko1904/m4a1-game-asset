# M4A1 in Unity 6 einbauen

1. `output/M4A1.fbx`, `output/M4A1_Kit2.fbx` und den Ordner `output/Textures` in `Assets/` ziehen.
   Die `.glb`-Dateien braucht Unity nicht.
2. Textur-Einstellungen (Inspector, danach „Apply“):
   - `..._Normal`: Texture Type = **Normal map**
   - `..._MaskMap`: **sRGB** ausschalten
   - `..._BaseColor`: so lassen
   - `..._ORM`: nur für Blender/glTF, in Unity nicht nötig
   - Alle: Max Size = **4096**, wenn du die volle Auflösung willst
3. Drei Materialien anlegen, je eins pro Textursatz: `M4A1_Receiver`, `M4A1_Attachments`, `M4A1_Kit2`.
   - **URP/Lit**: Base Map = BaseColor, Metallic Map = MaskMap (Smoothness-Quelle „Metallic Alpha“, Regler auf 1),
     Normal Map = Normal, Occlusion Map = MaskMap
   - **HDRP/Lit**: Base Map, Mask Map und Normal Map direkt zuweisen
4. In den FBX-Einstellungen unter „Materials“ die Materialien den Einträgen `M_M4A1_...` zuweisen.
   Unter „Model“: Normals = Import, Tangents = Calculate Mikktspace.

Maßstab: 1 Unity-Einheit = 1 Meter. Der Lauf zeigt nach +Z (vorwärts).

## Teile tauschen (Kit 2)

Jedes Kit-2-Teil sitzt in seiner FBX an derselben Stelle wie das Teil, das es ersetzt.
Teil als Kind des Sockets einhängen, lokale Position und Drehung auf 0.

| Kit-2-Teil | ersetzt | Socket |
|---|---|---|
| K2_Handguard_Slim | Handguard_RIS + Rail_Cover_* | SOCKET_Handguard |
| K2_Gas_Block_Low + K2_Front_Sight_* | Front_Sight_Gas_Block | SOCKET_Gas_Block / bleibt am Handschutz |
| K2_Muzzle_Suppressor | Muzzle_Flash_Hider | SOCKET_Muzzle_Device |
| K2_Magazine_45rd | Magazine_30rd | SOCKET_Magazine |
| K2_Foregrip_Vertical | – | bleibt am Handschutz |

## Animieren (lokale Achsen in Unity, vorwärts = +Z)

| Objekt | Bewegung |
|---|---|
| Bolt_Carrier, Charging_Handle | nach hinten schieben (−Z), ca. 0,05–0,08 m |
| Stock_Collapsible | einschieben (+Z), bis 0,075 m |
| Dust_Cover | um Z drehen, ca. 165° nach außen |
| Trigger, Fire_Selector | um X drehen |
| Rear_Sight_Leaf, K2_Front_Sight_Leaf | um X klappen, 90° |
| Magazine_* | nach unten herausziehen (−Y) |

## Modell ändern

`parts.py` = Formen und Maße (Millimeter), `finish.py` = Materialien, Beschriftung (`PAINT_NUMBER`), Export.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P build_m4a1.py -- final 4096
```

`-- draft` statt `-- final 4096` macht nur schnelle graue Testbilder.
