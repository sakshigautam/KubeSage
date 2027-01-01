
# OOMKilled

## Symptoms
- Container status is `OOMKilled`.
- Pod may restart repeatedly.
- Memory usage approaches or exceeds the container limit.

## Investigation
1. Confirm that `OOMKilled` appears in the terminated container status.
2. Compare pod memory metrics with the container memory limit and node capacity.
3. Inspect application logs before and after the restart.

## Remediation
- Size memory requests and limits from observed usage.
- Fix application memory leaks or tune cache sizes.
- Check whether a limit is too low for normal peak usage.
