# opsee-gitops

> **Part of the [OP.see platform](https://github.com/Soham-o/opsee).** OP.see decides whether a build may reach production, and keeps the proof.
>
> | Repository | Role |
> |---|---|
> | [opsee](https://github.com/Soham-o/opsee) | The control plane: checks evidence, applies the policy, asks people, deploys through Git, goes back |
> | [opsee-workflows](https://github.com/Soham-o/opsee-workflows) | The one trusted build: test, scan, publish, sign |
> | [opsee-demo-payments](https://github.com/Soham-o/opsee-demo-payments) | Demo service: payments |
> | [opsee-demo-orders](https://github.com/Soham-o/opsee-demo-orders) | Demo service: orders, calls payments |
> | **opsee-gitops** (you are here) | What should run in each environment. Argo CD follows it |

What should run in each environment. [Argo CD](https://argo-cd.readthedocs.io) makes the cluster equal to this repository.

```mermaid
flowchart LR
    opsee["OP.see"] -- "App opsee-deployer:<br/>writes only the image digest" --> repo["This repository<br/>main"]
    people["People"] -- "pull request" --> repo
    repo -- "read" --> argo["Argo CD"] --> dev["dev"] & staging["staging"] & prod["prod-sim"]
    repo -. "a digest OP.see did not write<br/>opens an incident" .-> opsee
```

**State today:** every digest is empty, because no version has been deployed with the real accounts yet. The way through this repository was tested on a disposable cluster with a copy of it.

| Folder | Content | Who changes it |
|---|---|---|
| `apps/` | One file per service and environment, with the image digest | OP.see changes the digest. A pull request changes the rest |
| `charts/service/` | The Helm chart for both services | Pull request |
| `argocd/` | One Argo CD project per environment, and the applications | Pull request |
| `cluster/` | Namespaces, quotas, default-deny network, and the image rule | Pull request |

An empty digest means that nothing runs. A digest that OP.see did not write opens an incident there.

**Nothing here is a secret.** The demo services need none.

## Check a change

`python3 tests/check.py` renders everything. It needs Helm.
