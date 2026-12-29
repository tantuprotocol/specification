# Decision examples for Tantu 2026-12-28

Each case starts with the same synthetic proposal and the same observation from section 10. Replace only the named top-level fields of the observation. A replacement object replaces its entire field, including any omitted aliases. Start again from the original observation for every case.

Pass the proposal and the modified observation to a local evaluator. Compare the two result strings with the expected object. At a receiving endpoint only the proposal is accepted. A real receiver obtains its own observations.

## Proposal

```json
{
  "base": {
    "manifest": "26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369",
    "revision": 1,
    "version": "build-1"
  },
  "change": "f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b",
  "checks": {
    "editorial": "2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
  },
  "decisions": {
    "policy": "e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
  },
  "reads": {
    "brief": "fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030"
  },
  "request": "edit-1",
  "spec": "tantu/2026-12-28",
  "work": "docs",
  "writes": {
    "page": "543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b",
    "preview": null
  }
}
```

## Baseline observation

```json
{
  "access": "granted",
  "assets": {
    "brief": "fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030",
    "page": "543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b",
    "preview": null
  },
  "candidate": "f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b",
  "checks": {
    "editorial": "2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
  },
  "coverage": "complete",
  "decisions": {
    "policy": "e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
  },
  "effect": "none",
  "head": {
    "manifest": "26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369",
    "revision": 1,
    "version": "build-1"
  },
  "record": null,
  "work": "docs"
}
```

## Cases in decision order

The first observation has a contradictory record. Several examples satisfy more than one condition. For instance, case 3 checks that revocation takes precedence over replay.

```json
[
  {
    "row": 1,
    "replace": {
      "access": "denied",
      "effect": "committed"
    },
    "expected": {
      "verdict": "reject",
      "reason": "invalid"
    }
  },
  {
    "row": 2,
    "replace": {
      "access": "denied",
      "work": "other"
    },
    "expected": {
      "verdict": "reject",
      "reason": "scope"
    }
  },
  {
    "row": 3,
    "replace": {
      "access": "denied",
      "effect": "committed",
      "record": "f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b"
    },
    "expected": {
      "verdict": "reject",
      "reason": "revoked"
    }
  },
  {
    "row": 4,
    "replace": {
      "access": "unknown",
      "effect": "unknown"
    },
    "expected": {
      "verdict": "hold",
      "reason": "access"
    }
  },
  {
    "row": 5,
    "replace": {
      "candidate": null,
      "effect": "unknown"
    },
    "expected": {
      "verdict": "hold",
      "reason": "effect"
    }
  },
  {
    "row": 6,
    "replace": {
      "candidate": null,
      "effect": "committed",
      "head": {
        "revision": 2,
        "version": "build-2",
        "manifest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      },
      "record": "f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b"
    },
    "expected": {
      "verdict": "replay",
      "reason": "committed"
    }
  },
  {
    "row": 7,
    "replace": {
      "effect": "committed",
      "record": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    },
    "expected": {
      "verdict": "reject",
      "reason": "request_reused"
    }
  },
  {
    "row": 8,
    "replace": {
      "candidate": null,
      "coverage": "unknown"
    },
    "expected": {
      "verdict": "hold",
      "reason": "candidate"
    }
  },
  {
    "row": 9,
    "replace": {
      "candidate": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "coverage": "unknown"
    },
    "expected": {
      "verdict": "reject",
      "reason": "changed"
    }
  },
  {
    "row": 10,
    "replace": {
      "coverage": "unknown"
    },
    "expected": {
      "verdict": "hold",
      "reason": "coverage"
    }
  },
  {
    "row": 11,
    "replace": {
      "assets": {
        "brief": "fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030",
        "page": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "preview": null
      },
      "decisions": {}
    },
    "expected": {
      "verdict": "hold",
      "reason": "missing"
    }
  },
  {
    "row": 12,
    "replace": {
      "assets": {
        "brief": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "page": "543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b",
        "preview": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    },
    "expected": {
      "verdict": "hold",
      "reason": "target"
    }
  },
  {
    "row": 13,
    "replace": {
      "assets": {
        "brief": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "page": "543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b",
        "preview": null
      },
      "decisions": {
        "policy": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    },
    "expected": {
      "verdict": "hold",
      "reason": "input"
    }
  },
  {
    "row": 14,
    "replace": {
      "checks": {
        "editorial": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      },
      "decisions": {
        "policy": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    },
    "expected": {
      "verdict": "hold",
      "reason": "decision"
    }
  },
  {
    "row": 15,
    "replace": {
      "checks": {
        "editorial": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      },
      "head": {
        "revision": 2,
        "version": "build-2",
        "manifest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    },
    "expected": {
      "verdict": "hold",
      "reason": "evidence"
    }
  },
  {
    "row": 16,
    "replace": {
      "head": {
        "revision": 2,
        "version": "build-2",
        "manifest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }
    },
    "expected": {
      "verdict": "recheck",
      "reason": "head"
    }
  },
  {
    "row": 17,
    "replace": {},
    "expected": {
      "verdict": "ready",
      "reason": "current"
    }
  }
]
```

These examples cover the decision table. Test original-byte parsing, authority, crash recovery and atomic application separately. See [conformance](https://tantuprotocol.org/conformance/).
