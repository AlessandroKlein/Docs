---
tags:
  - sema
  - soporte
  - limitaciones
---

# Limitaciones y bugs conocidos

> **Tipo:** Referencia / Soporte | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

Limitaciones vigentes derivadas del código actual. No se repiten como pendientes RBAC,
OTA ECDSA, deep sleep, migración, módulos reales, tests o histórico interno: esas
capacidades ya existen. La presencia de software no equivale a validación física.

## 1. Seguridad

| Limitación | Impacto / mitigación |
|---|---|
| HTTP sin TLS nativo | Credenciales y telemetría viajan en claro; usar red confiable, VLAN/VPN o proxy TLS |
| Web sin contraseña queda abierta | Definir `security.username` y `security.password`; `api_key` sola no cierra `webAuthed()` |
| Lecturas de telemetría y WebSocket sin autenticación propia | Restringir red y puerto 81; no exponer a Internet |
| Sesión web global | No hay multiusuario ni sesiones independientes |
| Firma OTA condicionada | Sin `security.otaPubKey` o `X-Signature` no se verifica ECDSA; la release debe exigirla por procedimiento |
| `server_key` y roles dependen de configuración | Revisar `security.roles` y aplicar privilegio mínimo |
| Config/backups contienen secretos | Cifrar y limitar acceso a exportaciones |

## 2. Configuración y aplicación

| Limitación | Detalle |
|---|---|
| Alcance desigual de endpoints parciales | Un formulario/`POST /config/*` puede aceptar menos campos que `PUT /config`; revisar handler |
| Pines fijos | Con `SEMA_PINS_FROM_FILE=1`, el perfil sobrescribe recursos cubiertos aunque la web envíe otros |
| Aplicación de specs depende del driver | `address`, `bus`, `uart` y `uart_port` no tienen efecto universal en todos los modelos |
| Cambios físicos pueden requerir reinicio | Red, SD, bus y pines no deben suponerse siempre calientes |
| `system.log_level` no es un logger completo | No sustituye instrumentación ni auditoría |
| Migración limitada a esquemas soportados | Probar backup y migración con el JSON real del consumidor |

## 3. Hardware

- La factoría conoce grupos incompatibles, pero no detecta todos los conflictos eléctricos.
- Varias instancias del mismo modelo dependen del driver; un objeto estático o recurso
  fijo puede limitarlas.
- PCNT no está disponible en todos los SoC y se desactiva en C3.
- ADC2 tiene restricciones con Wi-Fi en ESP32 clásico; pines strapping y flash están
  reservados según board.
- SPI compartido necesita CS correcto y revisión de concurrencia del diseño.
- Los transceivers RS485/CAN, radios, RTC y expansores requieren pruebas con módulos reales.
- La selección W5500/LAN8720A por software no corrige un circuito incompatible.

Las excepciones de PCB están en [PCB v1 correcciones](PCB-V1-CORRECCIONES.md) y
[Pines por board](PINES-POR-BOARD.md).

## 4. Energía y datos

| Limitación | Detalle |
|---|---|
| Deep sleep no es el default | Requiere perfil LowPower/UltraLowPower, modo distinto de AP, sensores y duración positiva |
| No hay configuración web completa del perfil | `PowerManager::setProfile()` es la API de código disponible |
| Batería por ADC mide tensión | No equivale a porcentaje, corriente, Wh o MPPT |
| Acumulados solo en RAM | Se pierden al reiniciar si el dominio no los persiste |
| Histórico interno escribe flash | Retención/rotación limitan tamaño, no eliminan desgaste |
| Backend `flash` | En esta versión usa la API LittleFS, no una partición raw independiente |
| Backup de configuración no exporta todo el histórico | Usar CSV o copiar archivos del backend |

## 5. Comunicaciones y automatización

- Store & Forward persistente y uniforme no está implementado para todos los publishers.
- MQTT/HTTP no proporcionan TLS extremo a extremo en todos los caminos.
- Reglas por umbral no sustituyen un PLC: revisar histéresis, acciones y repetición antes de
  accionar hardware crítico.
- El Servidor Central multiestación está fuera de alcance.
- LoRaWAN, Thread/Matter y coordinador domótico árbol son trabajo futuro, no capacidades
  actuales por tener drivers LoRa/ESP-NOW.

## 6. OTA y release

- Elegir el binario es responsabilidad del operador: board, flash y particiones deben
  coincidir.
- `demo` no es entrada OTA.
- El chequeo de versión no reemplaza validación de hash/firma ni una comparación SemVer
  completa en todos los casos.
- Un hash o firma correcta no prueba que el firmware funcione en el hardware.
- El manifest y los assets deben verificarse después de generarlos; su plan de nombres no
  prueba que una release esté publicada.

## 7. Validación

| Limitación | Estado |
|---|---|
| Ejecución de tests en hardware | Pendiente: no había ESP32 conectado; los tres suites solo se declaran compilados/enlazados |
| Matriz de diez builds | No se afirma su resultado hasta que el proceso finalice |
| CI de firmware | No hay workflow público funcional en el árbol local auditado |
| Cobertura nativa | No hay entorno `native` ni medición de cobertura |
| Pruebas eléctricas | Requieren hardware e instrumentación específicos |

## 8. Cómo reportar

Incluí versión SEMA/Base, entorno, board, configuración sin secretos, log serial y salida
de `/api/v1/system` y `/api/v1/diagnostics`. Distinguir “compila”, “se ejecutó en placa” y
“se publicó”. Para vulnerabilidades, seguir `SECURITY.md` y no publicar detalles
explotables.

## Ver también

- [Solución de problemas](Solucion-de-problemas.md) · [Pruebas y validación](Pruebas-y-validacion.md)
- [Seguridad](Seguridad.md) · [Mejoras y roadmap](Mejoras-y-roadmap.md)
- [Referencia de configuración](Referencia-configuracion.md)
