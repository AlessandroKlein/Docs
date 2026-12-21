---
tags:
  - sema
  - seguridad
---

# Seguridad

> **Tipo:** Referencia | **Estado:** Estable | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

Modelo implementado en ESP32-Base 0.14.1 (`HttpServer` y `ConfigManager`): claves API,
sesión web, RBAC, OTA con hash/firma y transporte HTTP sin TLS nativo.

## 1. Credenciales y sesión

| Configuración | Uso |
|---|---|
| `security.api_key` | Clave administradora para `X-API-Key` |
| `security.server_key` | Clave del Servidor Central; su rol se evalúa en `security.roles` |
| `security.extra_keys` | JSON de claves adicionales generables/revocables |
| `security.roles` | Asociación de identificadores de clave con roles RBAC |
| `security.username` / `security.password` | Login web; usuario por defecto `admin` |
| `security.otaPubKey` | Clave pública PEM X.509 para ECDSA/P-256 |

Si no hay `api_key`, `server_key` ni `extra_keys`, la autorización por clave permite el
acceso inicial. Si `security.password` está vacía, `webAuthed()` deja la web abierta.
Configurar solo `api_key` no cierra los caminos protegidos por la sesión web: definí
 también usuario y contraseña.

La cookie `sema_auth` es `HttpOnly` y `SameSite=Strict`, con una ventana deslizante de
una hora. El token se regenera al arrancar y existe una sesión global por dispositivo.
El login aplica bloqueo temporal tras cinco intentos fallidos.

## 2. RBAC implementado

`HttpServer::authorized(ApiRole requiredRole)` compara la clave con el rol requerido:

| Rol | Valor | Finalidad |
|---|---:|---|
| `viewer` | 1 | Lectura GET |
| `operator` | 2 | Lectura y configuración no crítica |
| `admin` | 3 | Funciones completas, incluidas seguridad, restart y OTA |
| `central_server` | 4 | Integración con Servidor Central |

`api_key` conserva privilegios de administrador. Las claves del servidor y adicionales
necesitan una asociación válida en `security.roles` para autorizar el rol correspondiente.
Los handlers usan el nivel requerido por la operación; una sesión web no sustituye el
control de clave en rutas que exigen `authorized()` explícitamente.

```json
{
  "security": {
    "api_key": "clave-admin-larga",
    "server_key": "clave-central-larga",
    "extra_keys": "{\"lectura\":\"clave-generada\"}",
    "roles": "{\"clave-central-larga\":\"central_server\",\"lectura\":\"viewer\"}"
  }
}
```

El ejemplo ilustra la forma JSON; no uses esas credenciales. El identificador que asocia
una clave adicional con su rol debe coincidir con el nombre usado en `extra_keys`.

## 3. Superficie pública y protegida

### Lecturas públicas

Entre las rutas de telemetría sin autenticación obligatoria están `status`, `health`,
`system`, `network`, `energy`, `diagnostics`, `capabilities`, `sensors`, `history`,
`events`, `alarms` y estados de GPIO/buses. El WebSocket del puerto 81 difunde mediciones
sin autenticación propia.

### Configuración y operaciones

Configuración, backup/restauración, escritura de GPIO/buses, calibración de veleta,
generación de claves y restart requieren sesión o clave según el handler. OTA exige la
autorización por clave y rol apropiado; la cookie por sí sola no es el contrato del upload.

La tabla normativa por ruta está en [API REST](API-REST.md). Ante una diferencia, el
handler de `HttpServer.cpp` es la fuente de verdad.

## 4. OTA: integridad y firma

El upload `POST /api/v1/ota` acepta multipart `firmware` y ofrece dos controles:

| Cabecera/configuración | Comprobación |
|---|---|
| `X-SHA256: <64 hex>` | SHA-256 de la partición escrita |
| `security.otaPubKey` + `X-Signature: <base64>` | Firma ECDSA/P-256 en formato ASN.1 DER sobre el hash |

La clave pública se espera en PEM X.509 SubjectPublicKeyInfo. Si la clave pública y la
cabecera están presentes, una firma inválida rechaza la actualización. La firma es
opcional en el código: configurar una política de release que la exija es responsabilidad
del operador.

SHA-256 detecta corrupción, pero no autentica al emisor. ECDSA autentica el contenido con
la clave privada correspondiente; tampoco cifra el transporte ni elige la board por vos.

## 5. Transporte y secretos

| Elemento | Estado |
|---|---|
| HTTP/API/login | Texto claro; sin TLS nativo |
| WebSocket :81 | Sin cifrado ni autenticación propia |
| `GET /api/v1/config` y backups | Incluyen secretos según configuración; manipular como archivos sensibles |
| Cookie | No puede llevar `Secure` de forma útil sin HTTPS |
| Chequeo de actualización | El cliente usa la configuración insegura indicada en el código; no es un canal de autenticación del release |

No expongas SEMA directamente a Internet. Usá una red confiable, VLAN/VPN o proxy
inverso con TLS y controles adicionales.

## 6. Recomendaciones

1. Definir `security.password` y una `api_key` larga antes de conectar el equipo.
2. Asignar el rol mínimo necesario a claves adicionales y al Servidor Central.
3. Restringir puertos 80/81 por firewall y proteger backups como secretos.
4. Firmar los binarios con ECDSA/P-256, distribuir solo la clave pública y verificar el
   artefacto antes de cargarlo.
5. Elegir el binario por `SEMA_BOARD_ID`, flash y particiones.
6. Rotar claves tras compartir una red no confiable y cerrar sesiones en equipos comunes.
7. No registrar claves ni backups completos en issues o documentación.

## 7. Limitaciones vigentes

- Sin TLS nativo, protección WebSocket ni auditoría completa de accesos.
- La sesión es global y no hay administración multiusuario.
- El rate limiting descrito se concentra en el login.
- Los datos de diagnóstico/telemetría pública pueden revelar red y hardware.
- La verificación de firma no se ejecuta si falta la clave pública o la cabecera.
- `central_server` es un rol de autorización; no implica negociación de protocolo.

## Ver también

- [API REST](API-REST.md) · [OTA y actualización](OTA-y-Actualizacion.md)
- [Configuración](Configuracion.md) · [Backup y restauración](Backup-y-restauracion.md)
- [ADR 0010](adr/0010-api-rest-v1-y-seguridad.md) · [ADR 0011](adr/0011-ota-con-rollback.md)
