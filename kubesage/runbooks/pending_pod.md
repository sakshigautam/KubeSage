
# Pending Pod

## Symptoms
- Pod phase remains `Pending`.
- Scheduler events report `Unschedulable` or resource pressure.

## Investigation
1. Read the scheduling events and pod conditions.
2. Check node capacity, taints, affinity, and topology constraints.
3. Verify PersistentVolumeClaim binding and StorageClass availability.

## Remediation
- Add or scale suitable nodes.
- Add the required toleration or correct affinity rules.
- Provision or bind storage and verify volume permissions.
