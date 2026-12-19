# Safety, privacy, and responsible use

- Research prototype only; no diagnosis, treatment advice, or clinical decision support is provided.
- Use synthetic demo volumes by default.
- Upload only data for which you have lawful authority and appropriate institutional approval.
- Do not expose the API publicly. The current prototype has no authentication, authorisation, audit logging, or tenant isolation.
- The backend reduces metadata exposure but does not perform complete DICOM/NIfTI de-identification. Burned-in pixel text and derived metadata can still identify people.
- Restrict local storage permissions, encrypt the host device, and delete data when no longer required.
- Do not commit imaging volumes, model weights, `.env` files, or logs containing sensitive data.
- Validate model outputs independently and never use them as clinical truth.
