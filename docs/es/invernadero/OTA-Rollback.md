---
tags:
  - invernadero
  - ota
  - rollback
---

# Procedimiento de Rollback OTA

> **Tipo:** Procedimiento | **Estado:** Estable | **Fecha:** 2026-12-11

El rollback OTA permite revertir a la partición de firmware anterior sin perder configuración (NVS) ni datos (SPIFFS). Está disponible desde v3.30.0.

## 1. Rollback desde la UI Web

### Paso a paso

1. Accede a la página **OTA** (`http://<IP>/ota`)
2. Verifica el estado de particiones en la tarjeta "Estado de Particiones"
3. Haz clic en el botón **Rollback** (rojo, con icono de retroceso)
4. Se abre un modal de confirmación:
   - Lee la advertencia: se perderán los cambios de la actualización actual
   - Confirma con el botón "Confirmar Rollback"
5. El dispositivo ejecutará:
   - `esp_ota_set_boot_partition(next_partition)`
   - Reinicio inmediato (`ESP.restart()`)
6. Al arrancar, el dispositivo estará en la versión anterior

### Estados de partición relevantes

| Estado | Significado |
|--------|-------------|
| `valid` | Partición verificada y funcional |
| `pending_verify` | Nueva, pendiente de confirmación tras arranque |
| `invalid` | Marcada como fallida, no se usará |
| `new` | Recién flasheada, no probada |

Solo se puede hacer rollback si la partición `next_update` está en estado `valid` o `pending_verify`.

## 2. Rollback vía API (REST)

```bash
# Con token de sesión o API token
curl -X POST -H "X-Auth-Token: <token>" http://<IP>/api/v1/ota/rollback
```

Respuesta exitosa (el dispositivo se reinicia, no hay respuesta HTTP completa):
```json
{"ok":true}
```

## 3. Rollback automático (Health Check)

El firmware incluye validación automática en arranque:

1. Al boot, `esp_ota_mark_app_valid_cancel_rollback()` confirma la partición actual
2. Si el firmware nuevo falla el **health check** (configurable, típicamente 3 veces):
   - Health monitor detecta estado degradado
   - Marca partición actual como `invalid`
   - Dispara rollback automático al reiniciar
3. El dispositivo arranca en la partición anterior (`valid`)

## 4. Testing del Rollback

### Prueba manual

```bash
# 1. Ver estado actual
curl -H "X-Auth-Token: <token>" http://<IP>/api/v1/ota/status

# 2. Ejecutar rollback
curl -X POST -H "X-Auth-Token: <token>" http://<IP>/api/v1/ota/rollback

# 3. Esperar reinicio (~5-10s) y verificar versión anterior
curl -H "X-Auth-Token: <token>" http://<IP>/api/v1/firmware
```

### Verificación en modo AP

El rollback funciona también en modo AP:
1. Conecta a la red `INVERNADERO-XXXXXX`
2. Accede a `http://192.168.4.1/ota`
3. Ejecuta rollback desde la UI

## 5. Casos de uso

| Escenario | Método recomendado |
|-----------|-------------------|
| Actualización con bugs en producción | UI Web (`/ota`) |
| Automatizado desde servidor central | API REST + MQTT |
| Fallo crítico detectado por health check | Automático |
| Testing de nuevas versiones | API + modal confirmación |

## 6. Consideraciones importantes

- **NVS y SPIFFS se preservan**: configuración, pines, logs, historial intactos
- **Requiere autenticación**: token de sesión admin o token de API persistente
- **Irreversible en el momento**: tras confirmar, no hay "undo" (excepto flashear de nuevo)
- **Verifica partición destino**: la UI muestra estado antes de confirmar
- **Tiempo de reinicio**: ~5-10 segundos hasta que el dispositivo responde de nuevo

## 7. Troubleshooting

| Problema | Solución |
|----------|----------|
| "no partition info" | Verificar tabla de particiones (doble app OTA requerida) |
| Partición destino `invalid` | Flashear firmware válido en esa partición primero |
| Error 500 | Revisar logs serie: `esp_ota_set_boot_partition` falló |
| Dispositivo no arranca tras rollback | Flash manual con `esptool.py` |

## 8. Referencias

- [OTA y Actualización](OTA-y-Actualizacion.md) - Visión general
- [API REST](API-REST.md#ota) - Endpoints completos
- [Compatibilidad](Compatibilidad.md) - Particiones por target