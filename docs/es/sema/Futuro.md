---
tags:
  - sema
  - futuro
---

# Mejoras opcionales y futuras — SEMA

> **Tipo:** Catálogo de ideas | **Fecha:** 2026-12-15 | **Firmware:** v1.117.0

Ideas no comprometidas. No repite capacidades ya implementadas: RBAC, claves revocables,
OTA SHA-256/ECDSA, deep sleep, histórico multi-backend, retención, agregación, export CSV,
módulos reales, RTC, drivers de expansión, dashboard multi-idioma/tema y watchdog por tarea.

## 1. Seguridad

| Idea | Resultado buscado |
|---|---|
| TLS/HTTPS local | Cifrar web, API y login sin depender de proxy |
| Gestión multiusuario | Sesiones independientes y auditoría por actor |
| Rotación asistida de claves | Renovación sin interrumpir integraciones |
| Política OTA obligatoria | Rechazar imágenes sin firma válida y verificar board/versión antes de escribir |

## 2. Comunicaciones

| Idea | Resultado buscado |
|---|---|
| LoRaWAN | Red sobre el driver LoRa existente |
| Zigbee multi-dispositivo | Gestión de red y dispositivos remotos |
| BLE | Configuración y concentradores |
| CoAP / MQTT-SN | Protocolos ligeros adicionales |
| Thread/Matter en targets compatibles | Integración con el stack adecuado y validación real |

## 3. Energía

| Idea | Resultado buscado |
|---|---|
| MPPT y carga solar | Telemetría/control del cargador |
| Químicas de batería | Curvas de descarga y estado de carga |
| Corriente y energía | Medición A/Wh y autonomía estimada |
| Perfiles por horario | Programación de consumo y wake |

## 4. Datos y confiabilidad

| Idea | Resultado buscado |
|---|---|
| Store & Forward persistente uniforme | Reenvío tras recuperar conectividad sin pérdida |
| Diagnóstico por sensor | Causa, último contacto y recuperación por driver |
| Safe Mode completo | Recuperación mínima ante fallos de arranque/configuración |
| CI y cobertura | Matriz automática, contratos API y pruebas nativas de lógica pura |
| Validación HIL | Buses y sensores reales en un banco repetible |

## 5. Plataforma

| Idea | Resultado buscado |
|---|---|
| Coordinador domótico árbol | Casa→Habitación→Dispositivo→Capacidad |
| Multiestación central | Dashboard agregado, mapas y alertas en el proyecto Servidor Central |
| Módulos instalables con permisos | Instalación/desinstalación real y recuperación de errores |

## Regla de actualización

Una idea sale de esta página cuando existe implementación y evidencia en
[CHANGELOG](CHANGELOG.md). Los compromisos accionables van en
[Mejoras y roadmap](Mejoras-y-roadmap.md); el estado histórico, en
[Evolución](Evolucion.md).
