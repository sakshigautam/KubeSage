
# CrashLoopBackOff

## Symptoms
- Container is restarting repeatedly.
- Status shows `CrashLoopBackOff`.

## Investigation
1. Read the current and previous container logs.
2. Check the termination reason and exit code.
3. Verify environment variables, configuration, dependencies, and probes.

## Remediation
- Repair the application startup failure or dependency configuration.
- Correct invalid commands or arguments.
- Adjust probe thresholds only after confirming that probes are the cause.
