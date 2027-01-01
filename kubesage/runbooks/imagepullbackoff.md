
# ImagePullBackOff

## Symptoms
- Pod status includes `ImagePullBackOff` or `ErrImagePull`.

## Investigation
1. Verify the image name and tag.
2. Check registry connectivity and authentication.
3. Verify that image pull secrets exist in the pod namespace.

## Remediation
- Use a valid image reference or registry endpoint.
- Correct registry credentials and image pull secrets.
- Inspect registry policies and network restrictions.
