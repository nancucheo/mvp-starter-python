// API pública de la feature de ejemplo (ADR-ST-012): App.tsx y las demás features importan solo desde
// este archivo, nunca desde sus carpetas internas. oxlint lo verifica (no-restricted-imports).
// La primera ola de un producto que cree una feature real borra esta carpeta.
export {}
