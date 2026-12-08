# Test Integrity Checklist

Use for any change in which an agent wrote, ported, or edited tests.

- [ ] every fix includes a test that fails on the old code and passes on the new, with both runs shown
- [ ] each new or changed check was seen to fail: a deliberate break of what it guards was caught, and the count of breaks tried and caught is reported
- [ ] no assertion was removed, loosened, or made conditional without approval
- [ ] no test was skipped, marked as expected to fail, or deleted without a recorded reason
- [ ] expected values were not regenerated from the new code's own output without review
- [ ] mocks do not replace the behavior under test
- [ ] ported tests do not depend on the old implementation's internals
- [ ] where it matters, tests run against the real interface or a production-like configuration
- [ ] the report states which option combinations are and are not covered
- [ ] for a migration, parity is shown against the reference system, not by test pass rate alone

To spot removed or changed assertions, compare the test folder against the base branch:

```text
git diff <base> -- tests/ | grep -E '^-.*(assert|expect|should)'
```

Every removed line it prints needs a reason in the completion packet.

See `VERIFICATION_FIRST_ENGINEERING.md`.
