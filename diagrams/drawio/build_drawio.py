#!/usr/bin/env python3
"""Generate the portfolio project diagrams as draw.io files (editable sources).
  python3 build_drawio.py OUTDIR            -> OUTDIR/<name>.drawio for every diagram
Every label below restates the project's own page text in src/data/projects.ts.
No host names, IPs or numbers that the page does not already state.
Palette matches the existing site diagrams (slate on #020617)."""
import os, sys
from xml.sax.saxutils import quoteattr

BG, BOX, TXT, MUTED, LINE = "#020617", "#0f172a", "#e2e8f0", "#94a3b8", "#64748b"
C = {"cyan": "#22d3ee", "green": "#34d399", "amber": "#fbbf24", "red": "#f87171",
     "slate": "#64748b", "violet": "#a78bfa"}
FONT = "fontFamily=Helvetica;html=0;"


class D:
    def __init__(self, name, w, h, title, sub):
        self.name, self.w, self.h, self.cells, self.n = name, w, h, [], 0
        self.text(title, 0, 14, w, 22, 16, TXT, bold=True)
        self.text(sub, 0, 38, w, 18, 11, MUTED)

    def _id(self):
        self.n += 1
        return f"c{self.n}"

    def _v(self, cid, label, style, x, y, w, h, parent="1"):
        self.cells.append(f'<mxCell id="{cid}" value={quoteattr(label)} style="{style}" vertex="1" parent="{parent}">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return cid

    def text(self, label, x, y, w, h, size=11, color=MUTED, bold=False, align="center"):
        st = f"text;{FONT}fontSize={size};fontColor={color};align={align};verticalAlign=middle;{'fontStyle=1;' if bold else ''}"
        return self._v(self._id(), label, st, x, y, w, h)

    def box(self, label, x, y, w, h, kind="cyan", size=12, bold=False, dashed=False):
        st = (f"rounded=1;arcSize=8;{FONT}fillColor={BOX};strokeColor={C[kind]};strokeWidth=1.5;"
              f"fontColor={TXT};fontSize={size};align=center;verticalAlign=middle;spacing=4;"
              f"{'fontStyle=1;' if bold else ''}{'dashed=1;' if dashed else ''}")
        return self._v(self._id(), label, st, x, y, w, h)

    def group(self, label, x, y, w, h, kind="slate"):
        st = (f"rounded=1;arcSize=3;{FONT}fillColor=none;dashed=1;strokeColor={C[kind]};strokeWidth=1;"
              f"fontColor={MUTED};fontSize=11;align=left;verticalAlign=top;spacingLeft=10;spacingTop=2;")
        return self._v(self._id(), label, st, x, y, w, h)

    def edge(self, s, t, label="", kind="slate", dashed=False, pts=(), ex=None, ey=None, nx=None, ny=None,
             straight=False):
        st = (f"{'' if straight else 'edgeStyle=orthogonalEdgeStyle;'}rounded=1;{FONT}strokeColor={C[kind] if kind != 'slate' else LINE};"
              f"strokeWidth=1.5;endArrow=block;endFill=1;endSize=6;fontColor={MUTED};fontSize=11;"
              f"labelBackgroundColor={BG};{'dashed=1;' if dashed else ''}")
        for k, v in (("exitX", ex), ("exitY", ey), ("entryX", nx), ("entryY", ny)):
            if v is not None:
                st += f"{k}={v};"
        if ex is not None or nx is not None:
            st += "exitPerimeter=0;entryPerimeter=0;"
        p = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts)
        arr = '<Array as="points">' + p + '</Array>' if pts else ""
        geo = f'<mxGeometry relative="1" as="geometry">{arr}</mxGeometry>'
        self.cells.append(f'<mxCell id="{self._id()}" value={quoteattr(label)} style="{st}" edge="1" parent="1" '
                          f'source="{s}" target="{t}">{geo}</mxCell>')

    def xml(self):
        return (f'<mxfile><diagram name="{self.name}"><mxGraphModel adaptiveColors="none" background="{BG}" '
                f'pageWidth="{self.w}" pageHeight="{self.h}"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                # full-bleed background so the exported bounds are exactly w x h
                f'<mxCell id="bg" value="" style="rounded=0;fillColor={BG};strokeColor=none;" vertex="1" parent="1">'
                f'<mxGeometry x="0" y="0" width="{self.w}" height="{self.h}" as="geometry"/></mxCell>'
                + "".join(self.cells) + "</root></mxGraphModel></diagram></mxfile>")


def task_queue():
    d = D("diagram-task-queue", 900, 450, "Task lifecycle in the queue",
          "pending and approved tasks are claimable; approved ones are claimed first")
    reaper = d.box("reaper\nhourly system cron", 180, 70, 140, 44, "slate", 11, dashed=True)
    pending = d.box("pending", 30, 160, 140, 64, "cyan", 13, bold=True)
    running = d.box("running\nlease + heartbeat", 400, 160, 150, 64, "cyan", 13)
    done = d.box("done", 700, 100, 170, 46, "green", 13, bold=True)
    failed = d.box("failed\nstays failed, listed", 700, 180, 170, 50, "red", 12)
    parked = d.box("needs_approval\nparked with a request", 400, 300, 150, 56, "amber", 12)
    approved = d.box("approved\nstate preserved", 30, 300, 140, 56, "amber", 12)
    expired = d.box("expired\nno answer in 72 h", 700, 302, 170, 50, "slate", 12)
    d.edge(pending, running, "claim: SKIP LOCKED, sets lease", "cyan", ex=1, ey=0.3, nx=0, ny=0.3)
    d.edge(running, pending, "release, state kept", ex=0, ey=0.75, nx=1, ny=0.75, dashed=True)
    d.edge(running, done, "", "green", ex=1, ey=0.3, nx=0, ny=0.5)
    d.edge(running, failed, "", "red", ex=1, ey=0.75, nx=0, ny=0.5)
    d.edge(running, parked, "park", "amber", ex=0.5, ey=1, nx=0.5, ny=0)
    d.edge(parked, approved, "human approves", "amber", ex=0, ey=0.5, nx=1, ny=0.5)
    d.edge(parked, expired, "72 h", ex=1, ey=0.5, nx=0, ny=0.5)
    d.edge(approved, running, "claimed ahead of pending", "amber", ex=1, ey=0.1, nx=0.2, ny=1, straight=True)
    d.edge(running, reaper, "lease expired, or NULL\nlease idle for 1 h", ex=0.5, ey=0, nx=1, ny=0.5, pts=[(475, 92)])
    d.edge(reaper, pending, "requeue", ex=0, ey=0.5, nx=0.5, ny=0, pts=[(100, 92)])
    d.box("Checked at claim time: at most 2 running per capability for job applications, at most 8 parked\n"
          "(blocks new claims, never a resume), and a ceiling of 15 new tasks a day.", 30, 384, 840, 44, "slate", 11,
          dashed=True)
    return d


def ha_dns():
    d = D("diagram-ha-dns", 900, 500, "DNS pair behind one virtual IP",
          "clients only ever talk to the virtual IP; whichever node holds it answers")
    clients = d.box("LAN clients", 370, 66, 160, 38, "slate", 12)
    vip = d.box("virtual IP\nkeepalived / VRRP, 8-char auth", 330, 132, 240, 50, "amber", 12)
    d.group("primary node", 20, 214, 390, 214)
    d.group("secondary node", 490, 214, 390, 214)
    rec_a = d.box("recursor :53\nvalidates DNSSEC", 35, 246, 145, 56, "cyan", 12)
    auth_a = d.box("authoritative\n:5300, internal\nonly, sqlite", 250, 246, 145, 56, "cyan", 11)
    auth_b = d.box("authoritative\n:5300, internal\nonly, sqlite", 505, 246, 145, 56, "cyan", 11)
    rec_b = d.box("recursor :53\nvalidates DNSSEC", 720, 246, 145, 56, "cyan", 12)
    for x in (35, 505):
        d.box("keepalived health check\ndig exit status, then the answer's\nshape: SOA, 7 fields, numeric serial\n"
              "fails: FAULT state, virtual IP released", x, 330, 360, 76, "green", 11)
    d.edge(clients, vip, "", ex=0.5, ey=1, nx=0.5, ny=0)
    d.edge(vip, rec_a, "holder answers", "amber", ex=0.25, ey=1, nx=0.5, ny=0, pts=[(390, 198), (107.5, 198)])
    d.edge(vip, rec_b, "on failover", "amber", dashed=True, ex=0.75, ey=1, nx=0.5, ny=0, pts=[(510, 198), (792.5, 198)])
    d.edge(rec_a, auth_a, "internal\nzones", ex=1, ey=0.5, nx=0, ny=0.5)
    d.edge(rec_b, auth_b, "internal\nzones", ex=0, ey=0.5, nx=1, ny=0.5)
    d.edge(auth_a, auth_b, "NOTIFY +\ntransfer", "green", ex=1, ey=0.5, nx=0, ny=0.5)
    d.text("Zone kind was NATIVE (sends no NOTIFY) with no replication behind it, so the two nodes served different "
           "data\nat the same serial. Set to MASTER, serial bumped, NOTIFY forced: all four zones verified matching.",
           20, 436, 860, 34, 11, MUTED)
    d.text("Failover test: authoritative stopped on the primary, check returned 1, virtual IP moved in about 4 s; "
           "20 probes over 40 s, 0 failed.", 20, 470, 860, 20, 11, C["green"])
    return d


def backups():
    d = D("diagram-verified-backups", 900, 500, "Nightly backup, restore-tested",
          "a backup that has never been restored is a hypothesis")
    d.group("one physical host since the November consolidation", 20, 70, 620, 290, "red")
    agent = d.box("agent host\n\nrestic snapshot, nightly 02:40\n3 PostgreSQL dumps\n2 SQLite via .backup API\n"
                  "git vault bare remote\nagent dirs, cron, config\n(skips venvs, caches, logs)\n\n"
                  "dead man's switch, every 10 min", 40, 100, 230, 236, "cyan", 11)
    backup = d.box("backup host\n\nrestic repository\nkeeps 14 daily, 8 weekly,\n6 monthly\n\n"
                   "watchdog, every 5 min", 390, 100, 230, 236, "green", 11)
    r2 = d.box("Cloudflare R2\n(offsite)\n\nnightly copy of every\nsnapshot, each one\nchecked for a copy",
               680, 100, 200, 236, "violet", 11)
    d.edge(agent, backup, "snapshot", "cyan", ex=1, ey=0.22, nx=0, ny=0.22)
    d.edge(backup, agent, "watches", ex=0, ey=0.55, nx=1, ny=0.55)
    d.edge(agent, backup, "watchdog state\nfile < 20 min old?", "amber", ex=1, ey=0.88, nx=0, ny=0.88)
    d.edge(backup, r2, "copy", "violet", ex=1, ey=0.3, nx=0, ny=0.3)
    restore = d.box("Restore test, scripted and re-runnable, into a scratch directory\n"
                    "restic check: no errors  |  conversation DB: 9,849 messages, 316 sessions  |  "
                    "SQLite integrity_check: ok  |  pg dump: valid, 132 entries", 20, 392, 860, 54, "green", 11)
    d.edge(backup, restore, "", "green", ex=0.5, ey=1, nx=0.564, ny=0)
    d.text("R2 is the copy that survives the shared host failing; moving the backup VM back to separate hardware "
           "is the open fix.", 20, 460, 860, 22, 11, MUTED)
    return d


def gitops():
    d = D("diagram-gitops-signed", 900, 540, "From commit to admitted pod",
          "nothing runs unless git declares it and its signature checks out")
    d.group("image repository", 20, 66, 260, 398, "slate")
    src = d.box("commit", 40, 94, 220, 38, "slate", 12)
    build = d.box("GitHub Actions: build image", 40, 160, 220, 40, "cyan", 12)
    sign = d.box("cosign keyless signature\nworkflow OIDC token, no key\nrecorded in Rekor", 40, 222, 220, 62, "cyan", 12)
    sbom = d.box("SPDX SBOM attestation", 40, 306, 220, 40, "cyan", 12)
    reg = d.box("registry", 40, 374, 220, 40, "cyan", 12)
    d.edge(src, build, "")
    d.edge(build, sign, "")
    d.edge(sign, sbom, "")
    d.edge(sbom, reg, "")
    d.group("gitops repository (public)", 320, 66, 260, 300, "slate")
    state = d.box("desired state for 3 clusters", 340, 94, 220, 38, "amber", 12)
    ci = d.box("CI validator\nkustomize build, k8s 1.36\nschema strict, no latest,\nprod pinned by digest,\n"
               "prune + wait everywhere", 340, 160, 220, 96, "green", 11)
    harness = d.box("break harness\n8 mutations, each must fail", 340, 290, 220, 50, "red", 11)
    d.edge(state, ci, "every PR")
    d.edge(harness, ci, "asserts it fails", "red")
    d.group("each of the 3 clusters", 620, 66, 260, 398, "slate")
    flux = d.box("Flux, read-only deploy key", 640, 94, 220, 38, "amber", 12)
    chain = d.box("infra, then policies, then apps\nprune + wait\nevery 10 / 10 / 1 min", 640, 160, 220, 60,
                  "amber", 11)
    kyv = d.box("Kyverno admission\ncert from a workflow in my\nGitHub org, logged in Rekor;\ntag rewritten to digest",
                640, 248, 220, 76, "green", 11)
    pod = d.box("signed: admitted,\npod runs the\nverified digest", 640, 370, 104, 70, "green", 11)
    deny = d.box("unsigned copy:\nrefused, no\nsignatures found", 756, 370, 104, 70, "red", 11)
    d.edge(state, flux, "pulls", "amber", ex=1, ey=0.5, nx=0, ny=0.5)
    d.edge(flux, chain, "")
    d.edge(chain, kyv, "apply")
    d.edge(kyv, pod, "", "green", ex=0.236, ey=1, nx=0.5, ny=0)
    d.edge(reg, kyv, "image", "cyan", ex=1, ey=0.5, nx=0, ny=0.7, pts=[(600, 394), (600, 301)])
    d.edge(kyv, deny, "", "red", ex=0.764, ey=1, nx=0.5, ny=0)
    d.text("Enforced in 2 namespaces, not cluster-wide. RKE2 node configuration is still outside git.",
           20, 486, 860, 22, 11, MUTED)
    return d


def watchdog():
    d = D("diagram-fleet-watchdog", 900, 470, "Two hosts watching each other",
          "a component's own report of its health is the least trusted signal")
    d.group("agent host", 20, 70, 400, 230, "slate")
    agents = d.box("agent runtime\nscheduled agent jobs", 40, 100, 200, 56, "cyan", 12)
    dead = d.box("dead man's switch\nsystem cron, every 10 min\nalerts if the watchdog's state\nfile is older than 20 min",
                 40, 196, 220, 88, "amber", 11)
    d.group("watchdog host", 480, 70, 400, 230, "slate")
    wd = d.box("watchdog.py\nsystem cron, every 5 min\n190 signals, 25 check modules\nits own SSH key", 500, 100,
               230, 88, "green", 11)
    stf = d.box("state file\nwritten every run", 500, 220, 130, 40, "slate", 11)
    fleet = d.box("rest of the fleet\nk8s, DNS, PKI, CI,\nstorage, public edge,\njob pipeline", 700, 326, 160, 74,
                  "slate", 11)
    hook = d.box("chat webhook, explicit User-Agent\nstable IDs: WD-XXXX\none alert, silence while stuck,\n"
                 "one recovery", 40, 326, 300, 74, "violet", 11)
    d.edge(wd, agents, "job last-run status, SSH, HTTP", "green", ex=0, ey=0.3, nx=1, ny=0.47)
    d.edge(wd, stf, "", ex=0.26, ey=1, nx=0.46, ny=0)
    d.edge(dead, stf, "reads its age", "amber", ex=1, ey=0.5, nx=0, ny=0.5)
    d.edge(wd, fleet, "checks", "green", ex=1, ey=0.5, nx=0.5, ny=0, pts=[(780, 144)])
    d.edge(wd, hook, "alerts", "violet", ex=0.65, ey=1, nx=1, ny=0.5, pts=[(649.5, 363)])
    d.edge(dead, hook, "alerts", "violet", ex=0.3, ey=1, nx=0.22, ny=0)
    d.text("Open gap: a job that never ran at all. Every check here reads the result of something that executed.",
           20, 420, 860, 22, 11, MUTED)
    return d


def dev_platform():
    d = D("diagram-dev-platform", 900, 500, "From branch push to merge",
          "a pipeline is not trusted until it has failed for the right reason")
    push = d.box("branch push\n(automation or me)", 20, 101, 170, 48, "slate", 12)
    d.group("Forgejo, on its own VM", 220, 70, 280, 276)
    pr = d.box("pull request\nrequired status checks", 240, 100, 240, 50, "cyan", 12)
    main = d.box("main (protected)\nmerged only after checks pass;\na direct push is rejected by the\npre-receive hook, even as admin",
                 240, 186, 240, 70, "amber", 11)
    d.box("repositories + PostgreSQL state,\nbacked up, restore-verified", 240, 282, 240, 44, "slate", 11)
    d.group("dev cluster (RKE2)", 600, 70, 280, 276)
    runners = d.box("3 runner pods, 2 slots each\nrunner + Docker-in-Docker\nsidecar (runs privileged)",
                    620, 100, 240, 70, "cyan", 11)
    job = d.box("each job\nclone with git, not the Node action\npytest from the repo root\ngitleaks", 620, 196, 240, 80,
                "green", 11)
    d.edge(push, pr, "", ex=1, ey=0.5, nx=0, ny=0.5)
    d.edge(push, main, "direct push:\nrejected", "red", dashed=True, ex=0.5, ey=1, nx=0, ny=0.5)
    d.edge(pr, main, "merge", "amber")
    d.edge(pr, runners, "runs checks", "cyan", ex=1, ey=0.5, nx=0, ny=(125 - 100) / 70)
    d.edge(runners, job, "")
    d.edge(job, main, "status", "green", ex=0, ey=(221 - 196) / 80, nx=1, ny=0.5)
    d.text("Trusted only after green, red, green on the same pipeline", 20, 362, 860, 20, 12, TXT, bold=True)
    b1 = d.box("a red run for the wrong reason\n(no node binary) proves nothing", 20, 392, 230, 50, "amber", 11)
    b2 = d.box("correct tree: passes", 335, 392, 230, 50, "green", 12)
    b3 = d.box("same tree, test broken again:\nfails on the sentinel assertion", 650, 392, 230, 50, "red", 11)
    d.edge(b1, b2, "clone with git", "green")
    d.edge(b2, b3, "break the test", "red")
    d.text("Open: the privileged sidecar is root-equivalent on whichever dev worker node it runs on.",
           20, 458, 860, 22, 11, MUTED)
    return d


def internal_pki():
    d = D("diagram-internal-pki", 900, 470, "24-hour certificates, renewed without a secret",
          "the renewal path, not the CA, is the part that was built and tested")
    d.group("CA VM, away from the hosts it authenticates", 20, 70, 260, 246)
    ca = d.box("step-ca\nroot + issuing CA\nstate in the nightly backup", 40, 100, 220, 90, "cyan", 12)
    d.box("JWK provisioner\n(issuance)", 40, 210, 220, 44, "slate", 11)
    d.box("ACME provisioner", 40, 266, 220, 36, "slate", 11)
    d.group("each internal service host", 330, 70, 290, 246)
    leaf = d.box("24-hour leaf certificate\nrenewed by a timer or over ACME", 350, 100, 250, 50, "green", 11)
    timer = d.box("systemd timer, every 15 min:\nstep ca renew, authenticated\nby the certificate itself", 350, 170,
                  250, 60, "cyan", 11)
    reload = d.box("reload script: restart only when\nthe certificate hash changes", 350, 250, 250, 50, "amber", 11)
    wd = d.box("watchdog\nthe renewal timer on each host,\nhours left on each leaf", 690, 150, 190, 90, "green", 11)
    d.box("public hostnames:\nCloudflare Universal SSL,\nnot this CA", 690, 256, 190, 60, "violet", 11, dashed=True)
    d.edge(ca, leaf, "issues", "cyan", ex=1, ey=(120 - 100) / 90, nx=0, ny=0.4)
    d.edge(timer, ca, "renew", "cyan", ex=0, ey=(180 - 170) / 60, nx=1, ny=(180 - 100) / 90)
    d.edge(timer, reload, "")
    d.edge(wd, timer, "checks", "green", ex=0, ey=(200 - 150) / 90, nx=1, ny=0.5)
    d.box("Open: the root key sits on the CA VM instead of offline. There is no CRL or OCSP; revocation relies on\n"
          "24-hour lifetimes. step-ca will not renew an expired certificate, so a host that is off for over a day\n"
          "needs its certificates re-issued.", 20, 344, 860, 64, "red", 11, dashed=True)
    d.text("A dead timer looks healthy at the CA. Hours left on each leaf is the signal that matters.",
           20, 424, 860, 22, 11, MUTED)
    return d


def sre_agent():
    d = D("diagram-sre-agent", 900, 520, "Alert to runbook, never to a raw command",
          "the responder names a runbook; the registry decides what runs")
    a = d.box("watchdog state", 20, 74, 180, 52, "slate", 12)
    b = d.box("responder tick\nsystem cron", 240, 74, 180, 52, "cyan", 12)
    c = d.box("one incident per alert\n(partial unique index)", 460, 74, 190, 52, "cyan", 11)
    t = d.box("read-only triage,\ndiagnosis attached", 690, 74, 190, 52, "cyan", 11)
    d.edge(a, b, "")
    d.edge(b, c, "")
    d.edge(c, t, "")
    d.group("runbook registry", 20, 160, 560, 104)
    name = d.box("runbook name\n+ arguments", 40, 190, 160, 56, "slate", 11)
    val = d.box("validate\narguments", 230, 190, 150, 56, "cyan", 12)
    argv = d.box("build argv", 410, 190, 150, 56, "cyan", 12)
    stop = d.box("no automatic fix:\nreport the diagnosis and stop\n(612 of 621 incidents)", 620, 160, 260, 104,
                 "slate", 11)
    d.edge(t, name, "names a runbook", "cyan", ex=0.1, ey=1, nx=0.5, ny=0, pts=[(709, 145), (120, 145)])
    d.edge(t, stop, "", ex=(750 - 690) / 190, ey=1, nx=(750 - 620) / 260, ny=0)
    d.edge(name, val, "")
    d.edge(val, argv, "")
    rate = d.box("rate limits are SQL rows, so a\nrestart cannot forget: 120 min\ncooldown, 3 a day; container\n"
                 "restart: 30 min, 4 a day", 20, 296, 250, 72, "amber", 11)
    auto = d.box("applied automatically, only two:\nre-pin a drifted scheduler job,\nrestart one allowlisted container",
                 300, 300, 280, 64, "green", 11)
    ssh = d.box("SSH to a short allowlist with its\nown key; the database host is\nexcluded and its key refused", 620,
                300, 260, 64, "cyan", 11)
    d.edge(argv, auto, "", "green", ex=0.5, ey=1, nx=(485 - 300) / 280, ny=0)
    d.edge(rate, auto, "", "amber")
    d.edge(auto, ssh, "")
    d.box("never in the registry, by design: delete, drop, power off, reboot,\nrotate credentials, edit network "
          "configuration", 20, 396, 560, 64, "red", 11, dashed=True)
    verify = d.box("verify by re-running the watchdog;\nan exit code of 0 never\ncloses an incident", 620, 396, 260, 64,
                   "green", 11)
    d.edge(ssh, verify, "")
    d.text("Open: forced-command SSH keys, so the server rejects anything off the list; an alert when the approval "
           "queue fills.", 20, 478, 860, 22, 11, MUTED)
    return d


def checkpulse():
    d = D("diagram-checkpulse", 900, 480, "Consensus before alerting",
          "a monitor goes DOWN only when two regions independently agree")
    users = d.box("agencies, clients,\nstatus page visitors", 20, 74, 170, 44, "slate", 11)
    cf = d.box("Cloudflare tunnel\n(the host opens\nno ports)", 20, 150, 170, 60, "violet", 11)
    d.group("one VPS, 1.9 GB of memory, seven containers", 230, 70, 420, 330)
    tun = d.box("tunnel\nconnector", 250, 104, 110, 48, "violet", 11)
    api = d.box("API", 380, 104, 250, 48, "cyan", 12)
    d.box("dashboard,\nstatus pages", 250, 174, 110, 48, "cyan", 11)
    beat = d.box("beat\nscheduler", 380, 174, 110, 48, "cyan", 11)
    worker = d.box("Celery\nworker pool", 510, 174, 120, 48, "cyan", 11)
    pg = d.box("PostgreSQL", 250, 244, 110, 44, "slate", 11)
    d.box("Redis", 380, 244, 110, 44, "slate", 11)
    det = d.box("incident detector: a monitor goes DOWN\nonly when 2 of 3 regions agree", 250, 316, 380, 60, "amber",
                12)
    probes = d.group("probes, 3 regions", 690, 70, 190, 236)
    d.box("region 1", 710, 120, 150, 40, "green", 12)
    d.box("region 2", 710, 180, 150, 40, "green", 12)
    d.box("region 3", 710, 240, 150, 40, "green", 12)
    alerts = d.box("alerts: Slack, Discord,\nTelegram, email, webhook", 690, 330, 190, 60, "violet", 11)
    d.edge(users, cf, "")
    d.edge(cf, tun, "", "violet", ex=1, ey=0.3, nx=0, ny=0.5, pts=[(215, 168), (215, 128)])
    d.edge(tun, api, "")
    d.edge(beat, worker, "")
    d.edge(probes, api, "results", "green", ex=0, ey=(128 - 70) / 236, nx=1, ny=0.5)
    d.edge(pg, det, "", "amber", ex=0.5, ey=1, nx=(305 - 250) / 380, ny=0)
    d.edge(det, alerts, "", "violet", ex=1, ey=(360 - 316) / 60, nx=0, ny=0.5)
    d.text("Incident: about 1,191 bot signups used the verification email as an oracle. Fix: Turnstile on every "
           "endpoint that can send email,\nand a separate transactional sending domain.", 20, 414, 860, 34, 11, MUTED)
    d.text("Honest status: three real accounts, no paying customers.", 20, 450, 860, 20, 11, C["amber"])
    return d


ALL = [task_queue, ha_dns, backups, gitops, watchdog, dev_platform, internal_pki, sre_agent, checkpulse]

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for f in ALL:
        d = f()
        p = os.path.join(out, d.name + ".drawio")
        open(p, "w").write(d.xml())
        print("wrote", p, d.w, "x", d.h, len(d.cells), "cells")
