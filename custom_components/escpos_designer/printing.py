"""Send a rendered design to the ESC/POS Thermal Printer integration."""

from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN, PRINTER_DOMAIN
from .printers import resolve_device_ids

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .rendering import DesignRenderer

PRINT_SERVICE = "print_image"
MAX_COPIES = 10
_LEGACY_IMAGE_ERROR = "File extension '' not allowed. Allowed:"


def _write_print_file(png: bytes) -> Path:
    """Write the already rendered PNG to a private, temporary file."""
    path: Path | None = None
    try:
        with NamedTemporaryFile(suffix=".png", prefix="escpos-designer-", delete=False) as file:
            path = Path(file.name)
            file.write(png)
        return path
    except OSError:
        if path is not None:
            path.unlink(missing_ok=True)
        raise


async def async_print_design(
    hass: HomeAssistant,
    renderer: DesignRenderer,
    document: dict[str, Any],
    *,
    variables: dict[str, Any] | None = None,
    device_ids: list[str] | None = None,
    copies: int = 1,
    fit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Render ``document`` and print it ``copies`` times; returns a short report."""
    if not hass.services.has_service(PRINTER_DOMAIN, PRINT_SERVICE):
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="printer_integration_unavailable"
        )
    try:
        targets = resolve_device_ids(hass, device_ids)
    except ValueError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="printer_not_selected",
            translation_placeholders={"reason": str(err)},
        ) from err

    output = await renderer.async_render(document, variables, fit=fit)
    if output.template_errors:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="template_error",
            translation_placeholders={"error": output.template_errors[0]},
        )

    copies = max(1, min(copies, MAX_COPIES))
    data = {
        "device_id": targets,
        "align": "center",
        "dither": "none",
        "cut": output.options["cut"],
        "feed": output.options["feed"],
    }

    async def print_image(image: str) -> None:
        await hass.services.async_call(
            PRINTER_DOMAIN, PRINT_SERVICE, {**data, "image": image}, blocking=True
        )

    inline_image = output.to_data_uri()
    try:
        await print_image(inline_image)
    except HomeAssistantError as err:
        # Legacy printer integrations reject data URIs as filenames before
        # spooling. Never retry unrelated failures or a multi-device request,
        # where some devices could already have printed.
        if len(targets) != 1 or not str(err).startswith(_LEGACY_IMAGE_ERROR):
            raise
        path = await hass.async_add_executor_job(_write_print_file, output.to_png())
        try:
            for _ in range(copies):
                await print_image(str(path))
        finally:
            await hass.async_add_executor_job(path.unlink, True)
    else:
        for _ in range(copies - 1):
            await print_image(inline_image)

    return {
        "printers": targets,
        "copies": copies,
        "width": output.image.width,
        "height": output.image.height,
        "warnings": output.warnings,
    }
