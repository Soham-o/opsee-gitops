# opsee-gitops

What should run in each environment. [Argo CD](https://argo-cd.readthedocs.io) makes the cluster equal to this repository.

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
