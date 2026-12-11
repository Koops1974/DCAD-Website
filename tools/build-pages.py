"""
DCAD site page generator.

Builds the homepage, thirteen service pages, four pillar pages, four county
pages, the contact page and the SEO assets (sitemap, robots, redirects) from
one data source so wording, chrome, metadata and links stay consistent.

    python tools/build-pages.py

Run from the project root. Set SITE_ORIGIN to the production domain before
publishing so canonical URLs, Open Graph tags and the sitemap are correct.
"""

import html
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Production origin used for canonical, OG and sitemap URLs. Change to match
# wherever the site is published (this is what Google treats as the real URL).
SITE_ORIGIN = os.environ.get("DCAD_ORIGIN", "https://www.dcad.co.uk")
SITE_NAME = "DCAD — Complete School IT & Digital Services"
TWITTER = "@dcaduk"

PHONE = "03300 553 993"
PHONE_HREF = "tel:03300553993"
EMAIL = "info@dcad.co.uk"
HELPDESK = "https://dcad.freshdesk.com/support/home"
REMOTE = "assets/TeamViewerQS.exe"
LINKEDIN = "http://www.linkedin.com/company/dcad-limited/"

# Formspree form id (https://formspree.io > New Form > copy the id after /f/).
# Set the real value here, or export DCAD_FORMSPREE_ID before running the build.
WA_NUMBER = "07947 192628"
WA_INTL = "447947192628"
WA_MESSAGE = "Hi DCAD, I'd like to ask about IT support for our school."
WA_LINK = "https://wa.me/%s?text=%s" % (WA_INTL, __import__("urllib.parse", fromlist=["quote"]).quote(WA_MESSAGE))
WA_TEL = "https://wa.me/" + WA_INTL

FORMSPREE_ID = os.environ.get("DCAD_FORMSPREE_ID", "mrpkelge")
FORMSPREE_URL = "https://formspree.io/f/%s" % FORMSPREE_ID

# Coverage wording used across the site
AREAS_SHORT = "Hertfordshire, Essex, Cambridgeshire &amp; London"
AREAS_PLAIN = "Hertfordshire, Essex, Cambridgeshire and London"
AREAS_TAIL = "nurseries, primary, secondary, MATs and colleges"
AREAS_TINY = "Herts, Essex, Cambridgeshire &amp; London"

SPRITE = """<svg width="0" height="0" class="sprite" aria-hidden="true" focusable="false">
  <defs>
    <g id="i-monitor" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="2.5" y="4" width="19" height="12.5" rx="2"/><path d="M9 20.5h6M12 16.5v4"/>
    </g>
    <g id="i-laptop" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="4.5" y="5" width="15" height="10" rx="1.5"/><path d="M2 19h20"/>
    </g>
    <g id="i-cap" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M12 4 2.5 8.5 12 13l9.5-4.5L12 4Z"/><path d="M6.5 10.8V16c0 1.6 2.6 2.8 5.5 2.8s5.5-1.2 5.5-2.8v-5.2"/>
    </g>
    <g id="i-wifi" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
      <path d="M2.5 8.8a15 15 0 0 1 19 0"/><path d="M6 12.4a10 10 0 0 1 12 0"/><path d="M9.4 15.9a5.2 5.2 0 0 1 5.2 0"/><circle cx="12" cy="19.6" r="1.1" fill="currentColor" stroke="none"/>
    </g>
    <g id="i-net" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="9" y="2.5" width="6" height="5.5" rx="1"/><rect x="2.5" y="16" width="6" height="5.5" rx="1"/><rect x="15.5" y="16" width="6" height="5.5" rx="1"/><path d="M12 8v4M5.5 16v-2h13v2"/>
    </g>
    <g id="i-shield" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M12 3 5 5.8v5.4c0 4.4 2.9 7.8 7 9.8 4.1-2 7-5.4 7-9.8V5.8L12 3Z"/><path d="m9.2 11.8 2 2 3.8-3.8"/>
    </g>
    <g id="i-lock" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="4.5" y="10" width="15" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><path d="M12 14.5v2.5"/>
    </g>
    <g id="i-users" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17.6" cy="9.4" r="2.4"/><path d="M15.6 20h5.4a4.8 4.8 0 0 0-3.6-4.6"/>
    </g>
    <g id="i-headset" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M4 14.5V12a8 8 0 0 1 16 0v2.5"/><rect x="2.5" y="13" width="4.2" height="7" rx="2.1"/><rect x="17.3" y="13" width="4.2" height="7" rx="2.1"/><path d="M19.4 20.2a3.6 3.6 0 0 1-3.4 2.3h-2.2"/>
    </g>
    <g id="i-gear" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="12" cy="12" r="3.3"/><path d="M12 2.6v2.8M12 18.6v2.8M2.6 12h2.8M18.6 12h2.8M5.3 5.3l2 2M16.7 16.7l2 2M18.7 5.3l-2 2M7.3 16.7l-2 2"/>
    </g>
    <g id="i-clip" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="5.5" y="4.5" width="13" height="16.5" rx="2"/><path d="M9.2 4.5V3h5.6v1.5"/><path d="M9 10.5h6M9 14h6M9 17.5h3.5"/>
    </g>
    <g id="i-badge" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="4" y="4" width="16" height="17" rx="2.2"/><circle cx="10" cy="10" r="2.2"/><path d="M6.6 17.2a3.6 3.6 0 0 1 6.8 0"/><path d="M15.4 8.6h2.4M15.4 11.6h2.4"/>
    </g>
    <g id="i-gate" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M4.6 21V5.4M19.4 21V5.4"/><path d="M2.8 5.4h3.6M17.6 5.4h3.6"/><path d="M8.2 21V9.6h7.6V21"/><path d="M8.2 13.4h7.6M12 9.6V21"/>
    </g>
    <g id="i-wrench" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M15.5 3.5a5 5 0 0 0-6 6.3L3 16.3 7.7 21l6.5-6.5a5 5 0 0 0 6.3-6l-3 3-2.5-.5-.5-2.5 3-3Z"/>
    </g>
    <g id="i-chart" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>
    </g>
  </defs>
</svg>"""

# ------------------------------------------------------------------ services
# box = hotspot rectangle over assets/school.webp, as left/top/width/height %
SERVICES: list[dict] = [
    dict(
        num="01", slug="classroom-technology", title="Classroom Technology",
        icon="i-monitor", accent="teal", pillar="Technical Infrastructure",
        one="Make technology a natural part of teaching, not a barrier to it.",
        scope=["Interactive panels", "Audio and visual solutions", "Classroom devices", "Installation and support"],
        help=["Interactive panels and classroom displays", "Audio and visual systems",
              "Wireless screen sharing and classroom connectivity", "Installation, configuration and staff training"],
        benefits=["Consistent classroom experience", "Less lesson time lost to technical issues",
                  "Better access to digital teaching resources"],
        start="Review existing displays, room layouts, connectivity and staff confidence.",
        related=["devices-for-learning-and-staff", "curriculum-and-learning-platforms", "support-and-service"],
        box=(24.87, 5.86, 13.35, 15.33),
    ),
    dict(
        num="02", slug="devices-for-learning-and-staff", title="Devices for Learning &amp; Staff",
        icon="i-laptop", accent="blue", pillar="Managed Services",
        one="Equip pupils and staff with devices that fit their roles and the school budget.",
        scope=["Laptops and PCs", "Tablets (iPad / Android)", "1:1 and shared devices", "Lifecycle and repairs"],
        help=["Laptops, desktops and Chromebooks", "Tablets and shared device schemes",
             "Device procurement and deployment", "Repairs, warranties and lifecycle planning"],
        benefits=["Reliable access to learning", "Predictable replacement costs", "Consistent device configurations"],
        start="Assess device age, curriculum requirements, accessibility and replacement priorities.",
        related=["mdm-and-device-management", "curriculum-and-learning-platforms", "it-audits-and-planning"],
        box=(39.06, 5.86, 13.67, 15.33),
    ),
    dict(
        num="03", slug="curriculum-and-learning-platforms", title="Curriculum &amp; Learning Platforms",
        icon="i-cap", accent="blue", pillar="Managed Services",
        one="Connect teaching, collaboration and administration through well-managed digital platforms.",
        scope=["Microsoft 365 / Google Workspace", "LMS and teaching tools", "Safeguarding in learning", "EdTech advice and rollout"],
        help=["Microsoft 365 and Google Workspace", "Learning platforms and classroom tools",
              "Identity, permissions and account lifecycle", "Staff training and adoption"],
        benefits=["Simpler collaboration", "Better managed access", "Reduced administrative workload"],
        start="Review licences, tenant settings, account provisioning and curriculum needs.",
        related=["mdm-and-device-management", "safeguarding-and-monitoring", "support-and-service"],
        box=(53.39, 5.86, 14.32, 15.33),
    ),
    dict(
        num="04", slug="wi-fi", title="Wi-Fi",
        icon="i-wifi", accent="blue", pillar="Technical Infrastructure",
        one="Deliver dependable wireless coverage across classrooms, offices and shared spaces.",
        scope=["Robust, high-performance wireless", "Secure segregated networks (staff, pupils, guests)", "Coverage, monitoring and support"],
        help=["Wireless surveys and coverage planning", "Managed access points",
              "Separate staff, pupil and guest networks", "Guest portals and access passes"],
        benefits=["Reliable connectivity", "Controlled visitor access", "Capacity for busy classrooms"],
        start="Review coverage, capacity, interference, authentication and network segregation.",
        related=["networking-and-infrastructure", "security-and-access", "it-audits-and-planning"],
        box=(68.49, 5.86, 12.70, 15.33),
    ),
    dict(
        num="05", slug="networking-and-infrastructure", title="Networking &amp; Infrastructure",
        icon="i-net", accent="teal", pillar="Technical Infrastructure",
        one="Build a resilient foundation for every connected system in the school.",
        scope=["Switching, cabling and Wi-Fi integration", "Reliable, scalable design", "On-site and remote monitoring", "Resilient and secure"],
        help=["Managed switches and structured cabling", "Network design and VLAN segregation",
              "Firewall and broadband coordination", "Infrastructure monitoring and documentation"],
        benefits=["Reduced downtime", "Clearer troubleshooting", "Scalable and secure infrastructure"],
        start="Review switch capacity, cabling, network diagrams, resilience and firewall rules.",
        related=["wi-fi", "security-and-access", "it-audits-and-planning"],
        box=(82.03, 5.86, 17.25, 15.33),
    ),
    dict(
        num="06", slug="it-governance-and-compliance", title="IT Governance &amp; Compliance",
        icon="i-shield", accent="purple", pillar="Audit &amp; Compliance",
        one="Give school leaders visibility and control over technology, risk and ongoing responsibilities.",
        scope=["Policies and procedures", "GDPR and data protection", "Online safety and filtering", "Keeping Children Safe in Education (KCSIE)"],
        help=["IT policies and procedures", "Data protection and security governance support",
              "Filtering and monitoring governance", "Asset, supplier and contract oversight"],
        benefits=["Clear accountability", "Evidence for leadership and governors", "Better informed decisions"],
        start="Review policies, ownership, review dates, evidence and outstanding risks against applicable requirements.",
        related=["it-audits-and-planning", "safeguarding-and-monitoring", "mdm-and-device-management"],
        box=(1.30, 24.90, 16.28, 15.92),
    ),
    dict(
        num="07", slug="it-audits-and-planning", title="IT Audits &amp; Planning",
        icon="i-clip", accent="purple", pillar="Audit &amp; Compliance",
        one="Understand where the school stands today and build a practical improvement plan.",
        scope=["Independent IT audits", "Risk and compliance checks", "Recommendations and roadmaps", "Budgeting and lifecycle planning"],
        help=["Independent IT audits", "Infrastructure, security and policy reviews",
              "Prioritised action plans", "Budgeting and lifecycle roadmaps"],
        benefits=["Clear priorities", "Evidence-based investment", "Trackable improvements"],
        start="Agree scope, gather evidence, inspect systems and produce a prioritised action register.",
        related=["it-governance-and-compliance", "networking-and-infrastructure", "support-and-service"],
        box=(1.04, 42.29, 16.93, 15.92),
    ),
    dict(
        num="08", slug="mdm-and-device-management", title="MDM &amp; Device Management",
        icon="i-gear", accent="purple", pillar="Managed Services",
        one="Manage school devices centrally throughout their working life.",
        scope=["Central device management (Intune, Jamf, Google)", "App and update deployment", "Security and compliance", "Remote support and control"],
        help=["Microsoft Intune, Jamf and Google device management", "Application and update deployment",
              "Device configuration and compliance policies", "Remote support and device retirement"],
        benefits=["Consistent security settings", "Simpler deployment", "Reduced manual administration"],
        start="Review enrolment, policies, ownership, updates and device compliance.",
        related=["devices-for-learning-and-staff", "security-and-access", "curriculum-and-learning-platforms"],
        box=(0.98, 59.77, 16.93, 16.89),
    ),
    dict(
        num="09", slug="security-and-access", title="Security &amp; Access",
        icon="i-lock", accent="blue", pillar="Cyber &amp; Safeguarding",
        one="Help protect the school site with controlled access and appropriate security systems.",
        scope=["Gate and door entry systems", "Access control and fobs", "Visitor management and sign in", "CCTV (where required)"],
        help=["Door access control and fobs", "Gate and intercom integration",
              "CCTV where appropriate", "Access permissions and leaver processes"],
        benefits=["Controlled access to restricted areas", "Clearer access records", "Better coordination of physical security"],
        start="Review entry points, access permissions, emergency egress and privacy requirements.",
        related=["gate-and-entrance-systems", "sign-in-and-visitor-management", "safeguarding-and-monitoring"],
        box=(81.25, 28.91, 17.77, 14.75),
    ),
    dict(
        num="10", slug="safeguarding-and-monitoring", title="Safeguarding &amp; Monitoring",
        icon="i-users", accent="blue", pillar="Cyber &amp; Safeguarding",
        one="Support the school&rsquo;s safeguarding responsibilities with effective technical controls and clear processes.",
        scope=["Web filtering and content control", "Device and user monitoring", "Alerts and reporting", "Support for statutory requirements"],
        help=["Web filtering and monitoring", "Device and user monitoring", "Alert routing and reporting",
              "Review of technical controls and escalation procedures"],
        benefits=["Better visibility of concerns", "Clearer escalation routes", "Evidence for safeguarding reviews"],
        start="Review filtering coverage, monitoring alerts, designated responsibilities and review evidence.",
        related=["it-governance-and-compliance", "security-and-access", "curriculum-and-learning-platforms"],
        box=(81.25, 45.70, 17.77, 14.16),
    ),
    dict(
        num="11", slug="support-and-service", title="Support &amp; Service",
        icon="i-headset", accent="teal", pillar="Managed Services",
        one="Keep technology working with a support approach aligned to school priorities.",
        scope=["Dedicated helpdesk", "On-site and remote support", "Proactive monitoring and maintenance", "User training and guidance"],
        help=["Helpdesk and remote support", "On-site technical assistance",
              "Proactive maintenance and monitoring", "Staff guidance and service reviews"],
        benefits=["Less disruption", "Clear routes to support", "Better visibility of recurring issues"],
        start="Agree support scope, escalation arrangements, service expectations and review frequency.",
        related=["it-audits-and-planning", "mdm-and-device-management", "classroom-technology"],
        box=(80.92, 61.52, 18.23, 13.87),
    ),
    dict(
        num="12", slug="sign-in-and-visitor-management", title="Sign In &amp; Visitor Management",
        icon="i-badge", accent="purple", pillar="Cyber &amp; Safeguarding",
        one="Make reception processes simpler while maintaining oversight of who is on site.",
        scope=["Staff, visitor and contractor sign in", "ID badges and visitor passes", "Safeguarding and emergency reports"],
        help=["Staff, visitor and contractor sign-in", "Visitor badges and passes",
              "Emergency roll-call reporting", "Integration and staff training"],
        benefits=["Consistent visitor records", "More efficient reception", "Support for emergency procedures"],
        start="Review visitor workflows, data retention, accessibility and emergency arrangements.",
        related=["gate-and-entrance-systems", "security-and-access", "safeguarding-and-monitoring"],
        box=(25.39, 76.86, 18.62, 11.33),
    ),
    dict(
        num="13", slug="gate-and-entrance-systems", title="Gate &amp; Entrance Systems",
        icon="i-gate", accent="teal", pillar="Cyber &amp; Safeguarding",
        one="Create a welcoming entrance with appropriate control over access to the school site.",
        scope=["Secure site access", "Intercom and video entry", "Integration with door access", "Safe and controlled environment"],
        help=["Gate access and video intercoms", "Remote release and entry workflows",
              "Integration with door access", "Maintenance and fault diagnosis"],
        benefits=["Controlled entry", "Simpler reception workflows", "Better oversight of access arrangements"],
        start="Review gate locations, safety requirements, emergency access and existing equipment.",
        related=["security-and-access", "sign-in-and-visitor-management", "networking-and-infrastructure"],
        box=(57.55, 75.98, 18.36, 12.30),
    ),
]

BY_SLUG = {s["slug"]: s for s in SERVICES}

PROCESS = [
    ("i-clip", "Strategy &amp; Consultancy", "Honest advice, an IT plan and a budget that fits your school."),
    ("i-wrench", "Design &amp; Installation", "Cabling, networks, devices and classroom tech installed properly."),
    ("i-gear", "Management &amp; Maintenance", "Monitoring, patching and updates before anyone notices a fault."),
    ("i-shield", "Security &amp; Safeguarding", "Filtering, access control and gate protection for pupils and data."),
    ("i-badge", "Compliance &amp; Governance", "Policies, GDPR and KCSIE evidence your governors can sign off."),
    ("i-cap", "Training &amp; Adoption", "Getting staff confident with the tools you have already paid for."),
    ("i-chart", "Ongoing Review &amp; Improvement", "Regular reporting and a roadmap that keeps moving with you."),
]

PILLARS = [
    ("01", "Managed Services",
     "Dedicated helpdesk, remote and on-site support, proactive monitoring, patching and lifecycle management. You call, an engineer answers.",
     ["Fast-response support across all four areas", "Microsoft 365 &amp; Google Workspace experts", "MDM: Intune, Jamf, Google"],
     "managed-services.html"),
    ("02", "Technical Infrastructure",
     "Switching, cabling, Wi-Fi, servers, cloud and the classroom hardware that teaching depends on — designed to scale and built to last.",
     ["Cisco Meraki &amp; Fortinet networking", "Interactive panels and AV", "Cloud migration and resilience"],
     "technical-infrastructure.html"),
    ("03", "Cyber &amp; Safeguarding",
     "Layered protection for pupils and data: filtering, monitoring, access control and gate security, aligned to KCSIE and the DfE standards.",
     ["Web filtering and content control", "Paxton access control &amp; Axxess IDs", "Alerts, reporting and statutory support"],
     "cyber-safeguarding.html"),
    ("04", "Audit &amp; Compliance",
     "Independent audits, risk checks, policies and a costed roadmap that turns your IT plan into a budget governors trust.",
     ["GDPR and data protection review", "RAG dashboard and action register", "Governor and trust reporting"],
     "audit-compliance.html"),
]

PARTNERS = ["Google for Education", "Microsoft 365", "Cisco Meraki", "Fortinet", "Smart", "Clever Touch",
            "Paxton Access Control", "Axxess Identification", "Lightspeed Systems", "School Broadband",
            "Intune", "Jamf"]

CASES: list[dict] = [
    dict(
        slug="net-academies-trust", name="NET Academies Trust", type="IT Transformation",
        accent="blue", image="assets/cases/net-academies-trust.jpg",
        setting="Multi-academy trust &middot; six primary schools",
        lead="Centralised network infrastructure, cloud-hosted Microsoft servers, interactive classrooms and dependable wireless across six academies.",
        intro="NET Academies Trust is a multi-academy trust managing six primary schools. The trust asked us to centralise its network infrastructure, improve data storage and accessibility, enhance classroom interactivity and deliver a consistent wireless experience everywhere.",
        needed="Before we started, the trust was running fragmented network systems with limited data accessibility, inadequate classroom technology, inconsistent wireless coverage and no standardised devices for pupils.",
        did=[
            ("Centralised network infrastructure",
             "Cloud-hosted Microsoft servers gave the trust improved stability, scalability and redundancy, with efficient data management, simplified software updates and easier collaboration between teachers, students and administrators."),
            ("Office 365 for data storage",
             "Secure cloud storage and real-time collaboration on documents, presentations and spreadsheets, retrievable from any location and any device."),
            ("Interactive panels for enhanced learning",
             "Panels installed in classrooms for multimedia, annotation and student participation, making lessons more dynamic and visual."),
            ("Wireless network management",
             "A full wireless assessment, strategically placed access points and optimised configuration removed dead zones across all six schools."),
            ("Chromebooks for pupils",
             "Lightweight, affordable standardised devices gave every pupil a personalised learning tool, and let teachers set online work, track progress and give immediate feedback."),
        ],
        results=[
            ("Academic excellence", "More engaging, personalised learning improved pupil motivation and achievement."),
            ("Administrative efficiency", "Centralised data and document sharing cut paperwork and freed staff for pupil-centred work."),
            ("Seamless connectivity", "Uninterrupted internet access supported research, collaboration and communication."),
            ("Cost savings", "Cloud servers and Chromebooks reduced hardware, maintenance and licensing costs, and central storage lowered data-loss risk."),
        ],
        outcome="The partnership created a technologically advanced environment across the whole trust — empowering teachers, students and administrators to embrace technology and elevate the quality of education.",
        services=["networking-and-infrastructure", "curriculum-and-learning-platforms", "classroom-technology", "wi-fi"],
        stats=[("6", "academies standardised"), ("1", "central network"), ("100%", "classrooms wireless")],
    ),
    dict(
        slug="tenterfield-nursery-school", name="Tenterfield Nursery School", type="Cloud Services",
        accent="teal", image="assets/cases/tenterfield-nursery-school.jpg",
        setting="Nursery school &middot; ages 2 to 5",
        lead="Migration to Microsoft Intune and Office 365, with a reliable, granular cloud backup service protecting the school's data.",
        intro="Tenterfield Nursery School is a leading early-years setting with a purpose-built learning environment and expansive outdoor area for children aged 2 to 5. The school partnered with us to embrace cloud computing — migrating to Microsoft Intune and Office 365, with particular emphasis on dependable cloud backup.",
        needed="Traditional on-premises systems were creating challenges around data management, security and collaboration. The school wanted cloud technology to streamline operations, improve data accessibility and make staff collaboration easier.",
        did=[
            ("Cloud migration",
             "We deployed Microsoft Intune and Office 365, giving the school a secure, scalable and feature-rich cloud environment."),
            ("Accessibility and collaboration",
             "Teachers and administrative staff can now reach files, documents and applications from anywhere, at any time, on any device — fostering teamwork and productivity."),
            ("Streamlined data management",
             "Storage was centralised and is managed through Intune, so staff spend time on their core responsibilities rather than infrastructure maintenance."),
            ("Reliable cloud backup",
             "Automated regular backups of critical data minimise the risk of loss from hardware failure, human error or unforeseen incidents, with data easily recoverable."),
            ("Granular file and folder backup",
             "Individual files and folders can be backed up and restored selectively, reducing backup time without needing a full system recovery."),
            ("Deduplication",
             "Only unique data blocks are stored, substantially reducing backup storage size and cost while keeping data available."),
        ],
        results=[
            ("Better collaboration", "Secure access to shared documents across the whole staff team."),
            ("Simpler management", "One centralised, Intune-managed store instead of on-premises servers."),
            ("Protected data", "Peace of mind that critical data is backed up and recoverable."),
            ("Optimised costs", "Deduplication keeps backup storage — and its cost — down."),
        ],
        outcome="Tenterfield can now focus on its core mission of providing quality early education, with confidence in its cloud infrastructure and backup strategy.",
        services=["curriculum-and-learning-platforms", "mdm-and-device-management", "networking-and-infrastructure"],
        stats=[("2-5", "age range supported"), ("365", "day automated backup"), ("1", "managed cloud tenancy")],
    ),
    dict(
        slug="spellbrook-school", name="Spellbrook School", type="Cloud Based Infrastructure",
        accent="purple", image="assets/cases/spellbrook-school.jpg",
        setting="Voluntary controlled primary &middot; ~100 pupils",
        lead="A full move to Microsoft 365, Intune device management and a serverless architecture that removed the cost of physical servers.",
        intro="Spellbrook Church of England Primary School (VC) is a small primary with just over a hundred pupils in the village of Spellbrook, between Sawbridgeworth and Bishops Stortford in East Hertfordshire, with close links to Great St Mary's Church in Sawbridgeworth.",
        needed="The school was running an outdated, traditional server-based system that was increasingly costly to maintain and unable to keep pace with evolving educational requirements. It wanted to modernise infrastructure, improve operational efficiency and enhance collaboration and productivity for staff and pupils.",
        did=[
            ("Migration to Microsoft 365",
             "Email, document management and collaboration moved to Microsoft 365 — Outlook, Teams, SharePoint and OneDrive — with secure access from any device and any location."),
            ("Device management with Microsoft Intune",
             "Centralised control of device configurations, policies and app installations reduced administrative overhead and improved device security and compliance."),
            ("Serverless architecture",
             "Applications and services were moved off physical servers entirely, eliminating their cost while increasing scalability, high availability and fault tolerance."),
        ],
        results=[
            ("Enhanced collaboration", "Teams and SharePoint made communication and knowledge sharing seamless across staff and pupils."),
            ("Improved productivity", "Email, files and applications available anywhere, on any device."),
            ("Streamlined device management", "Consistent configurations and secure, optimised app deployment across platforms."),
            ("Cost optimisation", "No costly physical servers to buy, maintain or replace."),
            ("Future-proofing", "Resources scale up or down with demand as the school grows."),
        ],
        outcome="Spellbrook now runs a modern, efficient, cloud-first infrastructure that supports teaching today and can adapt to whatever comes next.",
        services=["curriculum-and-learning-platforms", "mdm-and-device-management", "networking-and-infrastructure"],
        stats=[("~100", "pupils supported"), ("0", "physical servers"), ("3", "cloud workloads migrated")],
    ),
]

BY_CASE = {c["slug"]: c for c in CASES}

# ---------------------------------------------------------------------- blog
_BLOG_PATH = os.path.join(ROOT, "tools", "blog.json")
POSTS = json.load(io.open(_BLOG_PATH, encoding="utf-8")) if os.path.exists(_BLOG_PATH) else []
BY_POST = {p["slug"]: p for p in POSTS}


def clean_posts():
    """Trim Wix furniture from the extracted blocks: 'Updated:' lines and tag chips."""
    for post in POSTS:
        blocks = post["blocks"]
        if blocks and blocks[0][0] == "p" and blocks[0][1].startswith("Updated:"):
            if not post.get("date"):
                post["date"] = "2026-06-16"
            blocks = blocks[1:]
        while blocks and blocks[-1][0] == "li" and len(blocks[-1][1]) < 26:
            blocks = blocks[:-1]
        while blocks and blocks[-1][0] == "p" and blocks[-1][1].lower().startswith("sources:"):
            blocks = blocks[:-1]
        post["blocks"] = blocks
        words = sum(len(t.split()) for tag, t in blocks if tag in ("p", "li", "h2", "h3", "blockquote"))
        post["minutes"] = max(1, round(words / 220))
        first = next((t for tag, t in blocks if tag == "p"), "")
        post["excerpt"] = post.get("desc") or first[:150]


clean_posts()
POSTS_SORTED = sorted(POSTS, key=lambda x: x.get("date") or "", reverse=True)

# ------------------------------------------------------------------ IT audit
AUDIT_DOMAINS = [
    "Infrastructure, servers, cloud and network design",
    "Wi-Fi coverage, capacity and segregation",
    "Microsoft 365 and Google Workspace configuration",
    "Devices, MDM enrolment and lifecycle position",
    "Cyber security, firewall, patching and backups",
    "Filtering, monitoring and KCSIE expectations",
    "Access control, gates, doors and visitor systems",
    "Policies, GDPR, insurance and supplier contracts",
    "Budget, sustainability and replacement planning",
]

RAG = [
    ("Green", "rag--green", "Meets expected standards",
     "No action required beyond routine monitoring. Evidence recorded for governors.",
     "Annually"),
    ("Amber", "rag--amber", "Works, but carries risk",
     "A defined improvement with an owner and a date. Tracked on the action register.",
     "Each term"),
    ("Red", "rag--red", "Urgent risk to pupils, data or continuity",
     "Escalated to the head or business manager the same day, with a costed fix and interim controls.",
     "Weekly until closed"),
]

GOVERNOR_REPORTS = [
    "One-page RAG dashboard for the full ten domains",
    "Prioritised action register with owner, cost and target date",
    "Safeguarding and filtering evidence aligned to KCSIE",
    "Data protection and GDPR position summary",
    "Three-year capital and lifecycle budget forecast",
    "Annual governor pack plus mid-year progress review",
    "Plain-English summary — no vendor jargon to decode",
]

# ------------------------------------------------------------------- counties
LOCATIONS: list[dict] = [
    dict(
        name="Hertfordshire", slug="hertfordshire-school-it-support", accent="teal",
        title="School IT Support in Hertfordshire | DCAD",
        desc="School IT support, cyber security and IT audits for Hertfordshire schools, academies and MATs — Bishops Stortford, Hertford, Stevenage and Hatfield.",
        lead="IT support &amp; cyber security for schools across Hertfordshire.",
        intro="dcad limited has supported schools, academies and trusts across Hertfordshire since 2003. From Bishops Stortford and Hertford to Stevenage, Hatfield and Welwyn Garden City, we provide hands-on IT support that keeps your school running — term time and beyond.",
        towns=["Bishops Stortford", "Hertford", "Stevenage", "Hatfield", "Welwyn Garden City", "St Albans",
               "Ware", "Hoddesdon", "Buntingford", "Royston", "Berkhamsted", "Tring"],
        why=["We only work with schools — we understand safeguarding, GDPR and DfE requirements",
             "Fast response times, because IT problems don't wait until it's convenient",
             "Direct contact with your engineer, not a helpdesk ticket queue",
             "Flexible support to suit school budgets and term-time pressures",
             "Specialists in Microsoft 365, Google Workspace, cyber security and cloud services"],
        schools="Spellbrook Primary, Hollybush Primary, Tenterfield Nursery and many more across the county",
        faq=[("How quickly can you respond to a school in Hertfordshire?",
              "Most schools are on site within a working day, and remote support is usually same-day. Contracted response times are agreed in writing at the start."),
             ("Do you work with multi-academy trusts as well as single schools?",
              "Yes. We support standalone schools and MATs, including standardisation across academies and reporting to trust boards."),
             ("Can you audit our current IT provider's work?",
              "Yes. Our audits are independent — we assess what is in place today, grade it RAG and give you a costed plan whether you change provider or not.")],
    ),
    dict(
        name="Essex", slug="essex-school-it-support", accent="blue",
        title="School IT Support in Essex | DCAD",
        desc="School IT support, Wi-Fi, safeguarding and IT audits for Essex schools and trusts — Harlow, Epping, Saffron Walden and Chelmsford.",
        lead="IT support &amp; cyber security for schools across Essex.",
        intro="dcad limited has delivered specialist IT support to schools across Essex and the Hertfordshire border since 2003. We cover Harlow, Epping, Saffron Walden and the surrounding areas with the kind of reliable, education-focused support this region depends on.",
        towns=["Harlow", "Epping", "Saffron Walden", "Bishops Stortford", "Ongar", "Brentwood",
               "Chelmsford", "Braintree", "Dunmow", "Stansted Mountfitchet", "Great Dunmow", "Waltham Abbey"],
        why=["Education IT specialists — we understand the unique needs of schools",
             "Local engineers covering Harlow, Epping, Saffron Walden and surrounding areas",
             "Direct relationship with your engineer — no call centres or ticket queues",
             "Experts in Microsoft 365, Google Workspace, cyber security and cloud infrastructure",
             "Trusted by schools, academies and MATs across the Essex and Hertfordshire border"],
        schools="Manuden Primary, Clavering Primary, Epping Forest Trust and others throughout the region",
        faq=[("Which parts of Essex do you cover?",
              "The whole county, with most visits around Harlow, Epping, Saffron Walden, Ongar and Brentwood. Remote support covers any Essex school immediately."),
             ("Can you help our school move to Microsoft 365 or Google Workspace?",
              "Yes — migration, tenant configuration, identity and permissions, device enrolment and staff training are all part of the service."),
             ("Do you provide safeguarding filtering evidence for governors?",
              "We review filtering and monitoring coverage, then produce the evidence and RAG report governors and inspectors expect.")],
    ),
    dict(
        name="Cambridgeshire", slug="cambridgeshire-school-it-support", accent="purple",
        title="School IT Support in Cambridgeshire | DCAD",
        desc="School IT support, cyber security and IT audits for Cambridgeshire schools and MATs — Cambridge, Peterborough, Huntingdon, Ely and Royston.",
        lead="IT support &amp; cyber security for schools across Cambridgeshire.",
        intro="Alongside Hertfordshire and Essex we now support schools across Cambridgeshire — from Cambridge and Ely to Peterborough, Huntingdon and Royston. Same engineers, same direct relationship, same whole-school view of technology, security and governance.",
        towns=["Cambridge", "Peterborough", "Huntingdon", "Ely", "Royston", "Wisbech",
               "St Ives", "March", "Chatteris", "Newmarket", "Godmanchester", "Melbourn"],
        why=["Education-only specialists with over 50 years of combined school experience",
             "On-site and remote support across Cambridgeshire, usually same working day",
             "Cyber security and safeguarding built around KCSIE and DfE expectations",
             "Independent IT audits with RAG reports for governors and trust boards",
             "No account managers — you speak to the engineer who visits your school"],
        schools="Primary, secondary and first-phase schools across south Cambridgeshire, plus trusts spanning the county border",
        faq=[("Are you able to visit our school in Cambridge city centre?",
              "Yes. We plan visits around your timetable and handle access, parking and safeguarding requirements in advance."),
             ("Do you support schools that span two counties?",
              "Very often — MATs with schools in Cambridgeshire, Hertfordshire and Essex run one contract, one report format and one support route."),
             ("What does an audit cost?",
              "Audit scope is agreed first and priced as a fixed fee, so the report and governor pack never arrive as a surprise invoice.")],
    ),
    dict(
        name="London", slug="london-school-it-support", accent="amber",
        title="School IT Support in London | DCAD",
        desc="School IT support, cyber security and IT audits for London schools, academies and multi-academy trusts — Enfield, Barnet, Hackney and beyond.",
        lead="IT support &amp; cyber security for schools across London.",
        intro="We support schools, academies and multi-academy trusts across London, with a particular strength in the boroughs bordering Hertfordshire and Essex — Enfield, Barnet, Waltham Forest and Havering — and remote-first coverage for every London borough.",
        towns=["Enfield", "Barnet", "Waltham Forest", "Havering", "Redbridge", "Hackney",
               "Islington", "Tower Hamlets", "Haringey", "Barking &amp; Dagenham", "Camden", "Westminster"],
        why=["Remote-first support for any London school, with on-site visits planned around your day",
             "Strong track record with multi-academy trusts operating across several boroughs",
             "Filtering, monitoring and access control reviewed against KCSIE and the DfE standards",
             "Independent audits with RAG dashboards your governors' committee can act on",
             "One contract covering the thirteen areas of school IT — no juggling suppliers"],
        schools="Academies, free schools and trusts across north and east London boroughs",
        faq=[("Do you cover all London boroughs?",
              "Yes. On-site work is most efficient in north and east London; everywhere else is served remotely with scheduled visits."),
             ("Can you work under our trust's framework or funding agreement?",
              "We regularly work to trust frameworks, standardising support, reporting and security across academies."),
             ("How do you handle visitor and gate systems in a busy urban school?",
              "We integrate gates, doors, intercoms and visitor sign-in so reception has one workflow and safeguarding has one audit trail.")],
    ),
]

LOC_BY_SLUG = {l["slug"]: l for l in LOCATIONS}


# --------------------------------------------------------- pillar page groups
PILLAR_PAGES: list[dict] = [
    dict(
        slug="managed-services", name="Managed Services", accent="teal",
        title="Managed School IT Services | DCAD",
        desc="Dedicated school helpdesk, remote and on-site IT support, proactive monitoring and device lifecycle management for schools and trusts.",
        lead="A managed IT service built around the school calendar — answered by an engineer, not a ticket queue.",
        intro="Every school we support gets a named engineer, an agreed response matrix and proactive monitoring that catches faults before lessons do. You ring a number and speak to the person who will fix it.",
        bullets=["Dedicated helpdesk staffed by our own engineers", "Remote and on-site support, planned around the timetable",
                 "Proactive monitoring, patching and nightly backup checks", "Microsoft 365 and Google Workspace administration",
                 "Device lifecycle, warranty and replacement planning", "Termly service reviews with written reporting"],
    ),
    dict(
        slug="technical-infrastructure", name="Technical Infrastructure", accent="blue",
        title="School Technical Infrastructure &amp; Networks | DCAD",
        desc="School network design, structured cabling, Wi-Fi surveys, servers, cloud services and classroom technology installation for schools and trusts.",
        lead="The cables, switches, wireless, servers and cloud services that everything else in your school depends on.",
        intro="We design infrastructure that survives a full day of 900 pupils logging in — then document it properly, so the next engineer (and your next budget) knows exactly what is in place.",
        bullets=["Structured cabling and certified installations", "Managed switches, firewalls and VLAN segregation",
                 "Wi-Fi surveys, access points and guest portals", "Servers, storage and cloud migration",
                 "Interactive panels, AV and classroom devices", "Network diagrams and as-built documentation"],
    ),
    dict(
        slug="cyber-safeguarding", name="Cyber &amp; Safeguarding", accent="purple",
        title="School Cyber Security &amp; Safeguarding | DCAD",
        desc="School cyber security, web filtering, monitoring, access control and gate systems aligned to KCSIE and DfE expectations, with evidence for governors.",
        lead="Technical protection for pupils and data, documented so you can evidence it to governors and inspectors.",
        intro="Safeguarding is now a technology question as much as a people question. We put the controls in place, monitor them, and produce the evidence trail that Ofsted and your safeguarding lead need.",
        bullets=["Web filtering and content control review", "Device and user monitoring with alert routing",
                 "Identity, permissions and leaver processes", "Door access, fobs and gate intercom systems",
                 "CCTV where appropriate, with privacy review", "KCSIE and DfE filtering standards evidence pack"],
    ),
    dict(
        slug="audit-compliance", name="Audit &amp; Compliance", accent="amber",
        title="School IT Audits, RAG Reports &amp; Governor Reporting | DCAD",
        desc="Independent school IT audits with RAG-rated findings, prioritised action registers and plain-English reporting for governors and trust boards.",
        lead="Complete IT audits, RAG reports and governor reporting — evidence you can put straight in front of your committee.",
        intro="We audit what you have, grade every area red, amber or green, and hand you a costed plan. The same work produces your governor pack, safeguarding evidence and three-year budget.",
        bullets=["Independent whole-school IT audits", "RAG-rated dashboard across ten domains",
                 "Prioritised action register with owners and dates", "GDPR, insurance and policy review",
                 "Three-year capital and lifecycle forecast", "Annual governor pack and mid-year review"],
    ),
]

BY_PILLAR_SLUG = {p["slug"]: p for p in PILLAR_PAGES}


def li(items):
    return "\n".join("          <li>%s</li>" % i for i in items)


def chips(items):
    return "\n".join('        <li class="chip">%s</li>' % i for i in items)


def chrome(active=""):
    links = [
        ("index.html#map", "School map"),
        ("index.html#services", "Services"),
        ("audit-compliance.html", "IT audits"),
        ("index.html#areas", "Areas"),
        ("index.html#about", "About"),
        ("contact.html", "Contact"),
    ]
    nav = "\n".join(
        '      <a href="%s"%s>%s</a>' % (href, ' class="is-current"' if href == active else "", label)
        for href, label in links
    )
    return """<div class="topbar">
  <div class="wrap topbar__in">
    <p class="topbar__msg"><span class="dot-live"></span> Speak directly to an engineer — no sales team, no account managers.</p>
    <p class="topbar__links"><a href="%s">&#9742; %s</a><a href="mailto:%s">&#9993; %s</a><a class="topbar__wa" href="%s" target="_blank" rel="noopener">WhatsApp</a></p>
  </div>
</div>

<header class="head">
  <div class="wrap head__in">
    <a class="brand" href="index.html" aria-label="DCAD home">
      <span class="brand__mark">dcad</span>
      <span class="brand__txt"><strong>DCAD</strong><small>School IT &amp; Digital Services</small></span>
    </a>
    <nav class="nav" id="nav">
%s
    </nav>
    <div class="head__cta">
      <a class="btn btn--ghost" href="%s" data-rs-open>Remote support</a>
      <a class="btn btn--solid" href="contact.html">Free consultation</a>
    </div>
    <button class="burger" id="burger" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
  </div>
</header>""" % (PHONE_HREF, PHONE, EMAIL, EMAIL, WA_TEL, nav, REMOTE)


FOOTER = """<footer class="foot">
  <div class="wrap foot__in">
    <div class="foot__brand">
      <span class="brand__mark brand__mark--lg">dcad</span>
      <p>Complete school IT &amp; digital services. A single, trusted partner for your technology, security and governance requirements.</p>
      <p class="foot__contact"><a href="%s">%s</a> &nbsp;|&nbsp; <a href="mailto:%s">%s</a></p>
    </div>
    <nav class="foot__nav">
      <div><h4>Services</h4><a href="index.html#services">All thirteen services</a><a href="managed-services.html">Managed services</a><a href="technical-infrastructure.html">Technical infrastructure</a><a href="cyber-safeguarding.html">Cyber &amp; safeguarding</a><a href="audit-compliance.html">Audit &amp; compliance</a></div>
      <div><h4>Areas we cover</h4><a href="hertfordshire-school-it-support.html">School IT support in Hertfordshire</a><a href="essex-school-it-support.html">School IT support in Essex</a><a href="cambridgeshire-school-it-support.html">School IT support in Cambridgeshire</a><a href="london-school-it-support.html">School IT support in London</a></div>
      <div><h4>Company</h4><a href="index.html#about">About DCAD</a><a href="index.html#work">Case studies</a><a href="blog.html">Advice &amp; guides</a><a href="contact.html">Contact</a><a href="http://www.linkedin.com/company/dcad-limited/" target="_blank" rel="noopener">LinkedIn</a></div>
    </nav>
  </div>
  <div class="wrap foot__base">
    <p>&copy; <span id="year">2026</span> dcad limited &nbsp;|&nbsp; <a href="privacy-policy.html">Privacy Policy</a></p>
    <p class="foot__tiny">Supporting the education sector since 2003.</p>
  </div>
</footer>

<!-- ============ WHATSAPP CHAT WIDGET ============ -->
<div class="wa" id="wa">
  <div class="wa__card" id="waCard" role="dialog" aria-label="Message DCAD on WhatsApp" hidden>
    <div class="wa__head">
      <span class="wa__avatar" aria-hidden="true">dcad</span>
      <div class="wa__who">
        <strong>Chat with DCAD on WhatsApp</strong>
      </div>
      <button class="wa__close" id="waClose" type="button" aria-label="Close chat panel">&times;</button>
    </div>
    <div class="wa__body">
      <p class="wa__msg">Hi there &mdash; is something slowing your school down? Message us here and we&rsquo;ll get straight back to you.</p>
      <ul class="wa__quick">
        <li><button type="button" data-wa="We'd like a quote for IT support for our school.">Get a support quote</button></li>
        <li><button type="button" data-wa="We'd like to book a whole-school IT audit and RAG report for governors.">Book an IT audit</button></li>
        <li><button type="button" data-wa="We have an urgent IT problem affecting lessons today.">Urgent problem today</button></li>
      </ul>
    </div>
    <a class="wa__cta" id="waStart" href="https://wa.me/447947192628" target="_blank" rel="noopener">Start WhatsApp chat</a>
  </div>

  <button class="wa__bubble" id="waBubble" type="button" aria-expanded="false" aria-controls="waCard">
    <svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><path fill="currentColor" d="M16 3C8.8 3 3 8.8 3 16c0 2.3.6 4.5 1.7 6.4L3 29l6.8-1.7c1.9 1 4 1.6 6.2 1.6 7.2 0 13-5.8 13-13S23.2 3 16 3Zm0 23.6c-2 0-3.9-.5-5.5-1.5l-.4-.2-4 1 1.1-3.9-.3-.4a10.5 10.5 0 0 1-1.6-5.6C5.3 10.1 10.1 5.3 16 5.3s10.7 4.8 10.7 10.7S21.9 26.6 16 26.6Zm5.9-8c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.7.1-.2.3-.9 1.1-1.1 1.4-.2.2-.4.3-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6 0-.1-.7-1.6-.9-2.2-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.2.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4Z"/></svg>
    <span class="wa__ping" aria-hidden="true"></span>
    <span class="wa__tip">Chat on WhatsApp</span>
  </button>
</div>""" % (PHONE_HREF, PHONE, EMAIL, EMAIL)


RS_MODAL = """
<!-- ============ REMOTE SUPPORT CHOOSER ============ -->
<div class="rs" id="rs" hidden>
  <div class="rs__scrim" data-rs-close></div>
  <div class="rs__panel" role="dialog" aria-modal="true" aria-labelledby="rsTitle">
    <header class="rs__head">
      <div>
        <p class="rs__eyebrow">Remote support</p>
        <h2 id="rsTitle">Which device do you need help with?</h2>
        <p class="rs__sub">Pick your device and we&rsquo;ll show the quickest way in. Still stuck? Call <a href="tel:03300553993">03300 553 993</a> and you&rsquo;ll get an engineer.</p>
      </div>
      <button class="rs__close" type="button" data-rs-close aria-label="Close">&times;</button>
    </header>

    <div class="rs__grid">
      <section class="rs__card" data-accent="blue">
        <h3>Windows PC or laptop</h3>
        <p class="rs__rec"><span class="rs__badge">No download</span> Quick Assist is already built into Windows 10 &amp; 11.</p>
        <ol class="rs__steps">
          <li>Press the Windows key, type <strong>Quick Assist</strong>, press Enter.</li>
          <li>Click <strong>Get help</strong> and read us the 6-digit code.</li>
          <li>Click <strong>Allow</strong> when the screen-share prompt appears.</li>
        </ol>
        <p class="rs__alt">Or use TeamViewer instead:</p>
        <a class="btn btn--solid btn--block" href="assets/TeamViewerQS.exe" download>Download for Windows</a>
      </section>

      <section class="rs__card" data-accent="teal">
        <h3>Mac</h3>
        <p class="rs__rec"><span class="rs__badge">Download</span> TeamViewer QuickSupport for macOS.</p>
        <a class="btn btn--solid btn--block" href="https://download.teamviewer.com/download/TeamViewerQS.dmg" target="_blank" rel="noopener">Download for Mac</a>
        <p class="rs__note"><strong>First time only:</strong> right-click the file and choose <em>Open</em> to get past Gatekeeper, then in <em>System Settings &rsaquo; Privacy &amp; Security</em> allow <strong>Screen Recording</strong> and <strong>Accessibility</strong>. Without both, we see a black screen.</p>
      </section>
    </div>

    <p class="rs__foot">On a school Chromebook or tablet? Call us first &mdash; we support those from the management console, so there is nothing for you to install.</p>
  </div>
</div>"""

FOOTER = FOOTER + RS_MODAL


def clamp(text, limit=158, keep_tail=False):  # keep_tail: trim titles, keep the headline
    """Keep meta descriptions to a length Google will not truncate."""
    plain = html.unescape(text)
    if len(plain) <= limit:
        return text
    if keep_tail:
        # drop the trailing brand suffix before cutting the headline itself
        parts = plain.rsplit(" | ", 1)
        return parts[0] if len(parts) == 2 and len(parts[0]) <= limit else plain[:limit].rsplit(" ", 1)[0]
    cut = plain[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + "."


def canonical(path):
    return "%s/%s" % (SITE_ORIGIN, path.lstrip("/")) if path else SITE_ORIGIN + "/"


def head(title, desc, path="", jsonld=None, image="assets/school.webp"):
    desc = clamp(desc)
    title = clamp(title, 62, keep_tail=True)
    ld = ""
    if jsonld:
        ld = "\n".join(
            '<script type="application/ld+json">\n%s\n</script>' % json.dumps(j, indent=1, ensure_ascii=False)
            for j in jsonld
        )
    return """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a2540">
<meta name="author" content="dcad limited">
<meta property="og:type" content="website">
<meta property="og:site_name" content="DCAD">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%s/%s">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%s">
<meta name="twitter:description" content="%s">
<meta name="twitter:image" content="%s/%s">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css">
%s
</head>
<body>
%s
""" % (title, desc, canonical(path),
       title, desc, canonical(path), SITE_ORIGIN, image, title, desc, SITE_ORIGIN, image,
       ld, SPRITE)


def org_ld():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": SITE_ORIGIN + "/#organization",
        "name": "dcad limited",
        "alternateName": "DCAD School IT Support",
        "url": SITE_ORIGIN + "/",
        "logo": SITE_ORIGIN + "/assets/favicon.svg",
        "email": EMAIL,
        "telephone": "+44-3300-553-993",
        "foundingDate": "2003",
        "description": "Complete school IT and digital services: managed support, technical infrastructure, cyber and safeguarding, audit and compliance.",
        "sameAs": [LINKEDIN],
        "areaServed": [
            {"@type": "AdministrativeArea", "name": n}
            for n in ["Hertfordshire", "Essex", "Cambridgeshire", "Greater London"]
        ],
        "contactPoint": [
            {
                "@type": "ContactPoint",
                "telephone": "+44-3300-553-993",
                "contactType": "technical support",
                "areaServed": "GB",
                "availableLanguage": "English"
            }
        ]
    }


def website_ld():
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": SITE_ORIGIN + "/#website",
        "url": SITE_ORIGIN + "/",
        "name": SITE_NAME,
        "publisher": {"@id": SITE_ORIGIN + "/#organization"},
        "inLanguage": "en-GB"
    }


def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": canonical(path)}
            for i, (name, path) in enumerate(items)
        ]
    }


def service_ld(name, desc, url_path, area=None):
    data = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": name,
        "description": desc,
        "serviceType": "School IT support and consultancy",
        "provider": {"@id": SITE_ORIGIN + "/#organization"},
        "url": canonical(url_path),
        "areaServed": [
            {"@type": "AdministrativeArea", "name": a}
            for a in (area or ["Hertfordshire", "Essex", "Cambridgeshire", "Greater London"])
        ],
        "audience": {"@type": "EducationalAudience", "educationalRole": "student"},
        "offers": {"@type": "Offer", "url": canonical("contact.html")}
    }
    return data


def faq_ld(pairs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a}
            }
            for q, a in pairs
        ]
    }


def service_page(s):
    extra = audit_section("audit-compliance.html") if s["slug"] == "it-audits-and-planning" else ""
    related = "\n".join(
        """        <a class="tile" href="%s.html" data-accent="%s">
          <span class="tile__ico"><svg><use href="#%s"/></svg></span>
          <strong>%s</strong>
          <p>%s</p>
          <span class="tile__more">Explore service &rarr;</span>
        </a>""" % (r["slug"], r["accent"], r["icon"], r["title"], r["one"])
        for r in [BY_SLUG[x] for x in s["related"]]
    )
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html#map">&larr; Back to the school map</a></p>

    <header class="phead reveal in" data-accent="%s">
      <div class="phead__ico"><svg><use href="#%s"/></svg></div>
      <p class="eyebrow">Service %s of 13 &middot; %s</p>
      <h1>%s</h1>
      <p class="lead">%s</p>
      <div class="phead__actions">
        <a class="btn btn--solid" href="contact.html?service=%s">Discuss your requirements</a>
        <a class="btn btn--line" href="tel:%s">Call %s</a>
      </div>
      <ul class="chips">%s</ul>
    </header>

    <div class="cols">
      <section class="panel reveal">
        <h2>How we can help</h2>
        <ul class="ticks">%s</ul>
      </section>
      <section class="panel panel--soft reveal">
        <h2>Benefits for your school</h2>
        <ul class="ticks ticks--teal">%s</ul>
      </section>
    </div>

    <section class="panel panel--wide reveal">
      <h2>Where we start</h2>
      <p>%s</p>
      <h3>From review to ongoing support</h3>
      <p>We agree priorities and scope with school leaders, plan the work around school operations, and document the agreed solution and next steps — then keep it running through our managed service.</p>
    </section>

%s

    <section class="relate">
      <h2>Related services</h2>
      <div class="tiles">%s</div>
    </section>

    <section class="band band--slim reveal">
      <div>
        <h2>Not sure which area to start with?</h2>
        <p>A whole-school review maps every requirement against the thirteen services and gives you a costed, prioritised plan.</p>
      </div>
      <div class="band__btns">
        <a class="btn btn--big" href="it-audits-and-planning.html">Explore IT audits</a>
        <a class="btn btn--line btn--line-dark" href="contact.html?service=%s">Discuss your requirements &rarr;</a>
      </div>
    </section>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("%s | School IT Services | DCAD" % s["title"].replace("&amp;", "&"),
            "DCAD %s for schools & trusts. %s" % (
                s["title"].replace("&amp;", "&"),
                s["one"].replace("&rsquo;", "'").replace("&", "and")),
            path=s["slug"] + ".html",
            jsonld=[
                breadcrumb_ld([("Home", ""), ("Services", "index.html#services"), (s["title"].replace("&amp;", "&"), s["slug"] + ".html")]),
                service_ld(s["title"].replace("&amp;", "&"),
                           s["one"].replace("&rsquo;", "'").replace("&", "and"),
                           s["slug"] + ".html"),
            ]),
         chrome(s["slug"] + ".html"), s["accent"], s["icon"], s["num"], s["pillar"], s["title"], s["one"],
         s["slug"], PHONE_HREF, PHONE, chips(s["scope"]),
         li(s["help"]), li(s["benefits"]), s["start"], extra, related, s["slug"], FOOTER)


def contact_page():
    opts = "\n".join(
        '          <option value="%s">%s</option>' % (s["slug"], s["title"].replace("&amp;", "&"))
        for s in SERVICES
    )
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html#map">&larr; Back to the school map</a></p>
    <header class="phead reveal in" data-accent="teal">
      <p class="eyebrow">Contact</p>
      <h1>Speak to an engineer today</h1>
      <p class="lead">Tell us which part of the school needs attention. We will walk your site, map it against the thirteen services and hand you a costed plan — no obligation, no sales team.</p>
    </header>

    <div class="cols cols--form">
      <section class="panel panel--navy reveal">
        <h2>Direct lines</h2>
        <ul class="contact__list">
          <li><span>Phone</span><a href="%s">%s</a></li>
          <li><span>Email</span><a href="mailto:%s">%s</a></li>
          <li><span>Help desk</span><a href="%s" target="_blank" rel="noopener">dcad.freshdesk.com</a></li>
          <li><span>Remote support</span><a href="%s" data-rs-open>Choose your device</a></li>
          <li><span>Message us</span><a class="contact__wa" href="%s" target="_blank" rel="noopener">WhatsApp &nearr;</a></li>
          <li><span>Coverage</span><p>Hertfordshire, Essex, Cambridgeshire &amp; London — nurseries, primary, secondary, MATs and colleges</p></li>
        </ul>
        <p class="contact__note">Existing client? Log a call with the help desk and it comes straight to Darren and Martin.</p>
      </section>

      <form class="form reveal" id="form" action="%s" method="POST">
        <h3>Request a free consultation</h3>
        <input type="hidden" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true">
        <input type="hidden" name="_subject" id="subject" value="New school IT enquiry from the DCAD website">
        <input type="hidden" name="service_label" id="serviceLabel" value="Whole-school review">
        <input type="hidden" name="source_page" value="contact.html">
        <input type="hidden" name="submitted_at" id="submittedAt">
        <div class="field"><label for="school">School / Trust</label><input id="school" name="school" type="text" autocomplete="organization" required></div>
        <div class="grid2">
          <div class="field"><label for="name">Your name</label><input id="name" name="name" type="text" autocomplete="name" required></div>
          <div class="field"><label for="role">Role</label><input id="role" name="role" type="text" placeholder="Head, business manager, IT lead"></div>
        </div>
        <div class="grid2">
          <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required></div>
          <div class="field"><label for="phone">Phone</label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
        </div>
        <div class="field">
          <label for="need">Area of interest</label>
          <select id="need" name="service">
            <option value="whole-school">Whole-school review</option>
%s
            <option value="other">Something else</option>
          </select>
        </div>
        <div class="field"><label for="message">What would you like help with?</label><textarea id="message" name="message" rows="5" required></textarea></div>
        <button class="btn btn--solid btn--block" type="submit" id="formSubmit">Send enquiry</button>
        <p class="form__status" id="formStatus" role="status" aria-live="polite"></p>
        <p class="form__hint">Prefer to talk it through? Call <a href="%s">%s</a> and you will get Darren or Martin, not a switchboard.</p>
      </form>
    </div>

    <section class="tiles tiles--quick reveal">
      <a class="tile" href="it-audits-and-planning.html" data-accent="purple">
        <span class="tile__ico"><svg><use href="#i-clip"/></svg></span>
        <strong>Book an independent audit</strong>
        <p>A prioritised action register and a budget roadmap your governors can sign off.</p>
        <span class="tile__more">Explore service &rarr;</span>
      </a>
      <a class="tile" href="safeguarding-and-monitoring.html" data-accent="blue">
        <span class="tile__ico"><svg><use href="#i-users"/></svg></span>
        <strong>Safeguarding health check</strong>
        <p>Filtering, monitoring and escalation reviewed against KCSIE expectations.</p>
        <span class="tile__more">Explore service &rarr;</span>
      </a>
      <a class="tile" href="index.html" data-accent="teal">
        <span class="tile__ico"><svg><use href="#i-monitor"/></svg></span>
        <strong>Explore the school map</strong>
        <p>Click any area of the campus to see exactly what we cover there.</p>
        <span class="tile__more">Back to the map &rarr;</span>
      </a>
    </section>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("Contact DCAD | School IT Support &amp; IT Audits",
            clamp("Request a free school IT consultation, whole-school audit or RAG report for governors. %s. Call %s." % (AREAS_TINY, PHONE)),
            path="contact.html",
            jsonld=[breadcrumb_ld([("Home", ""), ("Contact", "contact.html")])]),
         chrome("contact.html"), PHONE_HREF, PHONE, EMAIL, EMAIL, HELPDESK, REMOTE, WA_TEL, FORMSPREE_URL, opts, PHONE_HREF, PHONE, FOOTER)


def hot_tag(s):
    l, t, w, h = s["box"]
    cx, cy = l + w / 2, t + h / 2
    title = s["title"].replace("&amp;", "&")
    return ('        <a class="hot" data-slug="%s" data-accent="%s" href="%s.html"\n'
            '           aria-label="%s" title="%s"\n'
            '           style="left:%.4f%%;top:%.4f%%;width:%.4f%%;height:%.4f%%;--cx:%.4f%%;--cy:%.4f%%">\n'
            '          <span class="hot__num">%s</span>\n'
            '        </a>') % (s["slug"], s["accent"], s["slug"], title, title, l, t, w, h, cx, cy, s["num"])


def tile_tag(s):
    return """        <a class="tile" href="%s.html" data-slug="%s" data-accent="%s">
          <span class="tile__ico"><svg><use href="#%s"/></svg></span>
          <span class="tile__num">%s</span>
          <strong>%s</strong>
          <p>%s</p>
          <span class="tile__more">Explore service &rarr;</span>
        </a>""" % (s["slug"], s["slug"], s["accent"], s["icon"], s["num"], s["title"], s["one"])


def pillar_tag(p):
    num, title, body, bullets, href = p
    return """      <article class="pillar reveal">
        <span class="pillar__num">%s</span>
        <h3>%s</h3>
        <p>%s</p>
        <ul>%s</ul>
        <a href="%s">Talk to us about this</a>
      </article>""" % (num, title, body, "".join("<li>%s</li>" % b for b in bullets), href)


def step_tag(i, p):
    icon, title, body = p
    return """      <li class="step reveal">
        <span class="step__ico"><svg><use href="#%s"/></svg></span>
        <h3>%s</h3>
        <p>%s</p>
      </li>""" % (icon, title, body)


def case_tag(c):
    return """      <a class="case" href="%s.html" data-accent="%s">
        <img src="%s" alt="%s — %s" width="1200" height="800">
        <span class="case__body">
          <span class="case__type">%s</span>
          <strong>%s</strong>
          <p>%s</p>
          <span class="case__more">Read the case study &rarr;</span>
        </span>
      </a>""" % (c["slug"], c["accent"], c["image"], c["name"], c["setting"], c["type"], c["name"], c["lead"])


def faq_items(pairs):
    return "\n".join(
        """      <details class="faq__item"%s>
        <summary>%s</summary>
        <p>%s</p>
      </details>""" % (" open" if i == 0 else "", q, a)
        for i, (q, a) in enumerate(pairs)
    )


def rag_rows():
    return "\n".join(
        """        <div class="rag__row %s">
          <span class="rag__band">%s</span>
          <div><h3>%s</h3><p>%s</p></div>
          <span class="rag__cadence">%s</span>
        </div>""" % (cls, band, meaning, action, cadence)
        for band, cls, meaning, action, cadence in RAG
    )


def audit_section(path="audit-compliance.html"):
    return """    <section class="audit" id="audit">
      <div class="wrap">
        <header class="sec-head reveal">
          <p class="eyebrow">Complete IT audit &amp; RAG report</p>
          <h2>We can carry out a complete IT audit of your school &mdash; and hand governors a RAG report</h2>
          <p class="sec-sub">One independent review of everything you already pay for, graded red, amber or green across ten domains, with the evidence your governing board and trust expect.</p>
        </header>

        <div class="audit__grid">
          <section class="panel reveal">
            <h3>What the audit covers</h3>
            <ul class="ticks ticks--plain">%s</ul>
            <p class="audit__note">Scope is agreed with you first and priced as a fixed fee. The audit is independent &mdash; it works whether or not you change provider.</p>
          </section>

          <section class="rag reveal">
            <h3>How we grade each area</h3>
%s
            <p class="audit__note">Every finding gets an owner, a cost and a date. Nothing is closed until the evidence is on file.</p>
          </section>

          <section class="panel panel--navy reveal">
            <h3>Reporting for governors</h3>
            <ul class="ticks ticks--light">%s</ul>
            <div class="audit__cta">
              <a class="btn btn--solid" href="contact.html?service=it-audits-and-planning">Book an audit</a>
              <a class="btn btn--line btn--line-dark" href="%s">How the audit works</a>
            </div>
          </section>
        </div>
      </div>
    </section>""" % (li(AUDIT_DOMAINS), rag_rows(), li(GOVERNOR_REPORTS), path)


def areas_section():
    cards = "\n".join(
        """        <a class="area" href="%s.html" data-accent="%s">
          <span class="area__badge">%s</span>
          <strong>School IT support in %s</strong>
          <p>%s</p>
          <span class="area__towns">%s</span>
          <span class="tile__more">Explore %s coverage &rarr;</span>
        </a>""" % (l["slug"], l["accent"], l["name"], l["name"], l["lead"],
                   ", ".join(l["towns"][:4]) + " and more", l["name"])
        for l in LOCATIONS
    )
    return """    <section class="areas" id="areas">
      <div class="wrap">
        <header class="sec-head reveal">
          <p class="eyebrow">Areas we cover</p>
          <h2>Hertfordshire, Essex, Cambridgeshire &amp; London</h2>
          <p class="sec-sub">Remote-first support for every school across these four areas, with on-site visits planned around your timetable. Same engineers, same thirteen services, same RAG reporting.</p>
        </header>
        <div class="areas__grid reveal">
%s
        </div>
      </div>
    </section>""" % cards


def location_page(l):
    tiles = "\n".join(tile_tag(s) for s in SERVICES)
    others = "\n".join(
        """        <a class="tile" href="%s.html" data-accent="%s">
          <span class="tile__ico"><svg><use href="#i-gate"/></svg></span>
          <strong>School IT support in %s</strong>
          <p>%s</p>
          <span class="tile__more">See %s coverage &rarr;</span>
        </a>""" % (o["slug"], o["accent"], o["name"], o["lead"], o["name"])
        for o in LOCATIONS if o["slug"] != l["slug"]
    )
    towns = "\n".join('        <li class="chip">%s</li>' % t for t in l["towns"])
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html#map">&larr; Back to the school map</a></p>

    <header class="phead reveal in" data-accent="%s">
      <p class="eyebrow">Areas we cover &middot; %s</p>
      <h1>School IT support in %s</h1>
      <p class="lead">%s Trusted by schools across the county since 2003.</p>
      <div class="phead__actions">
        <a class="btn btn--solid" href="contact.html?service=whole-school">Request a free consultation</a>
        <a class="btn btn--line" href="tel:%s">Call %s</a>
      </div>
    </header>

    <div class="cols">
      <section class="panel reveal">
        <h2>Support for %s schools</h2>
        <p>%s</p>
        <h3>Towns and areas we visit</h3>
        <ul class="chips">%s</ul>
      </section>
      <section class="panel panel--soft reveal">
        <h2>Why %s schools choose DCAD</h2>
        <ul class="ticks">%s</ul>
        <p class="panel__foot-note"><strong>Schools we support:</strong> %s.</p>
      </section>
    </div>

    <section class="mini">
      <div class="mini__item reveal"><strong>Same working day</strong><span>remote response for %s schools</span></div>
      <div class="mini__item reveal"><strong>Next working day</strong><span>on-site engineer visit</span></div>
      <div class="mini__item reveal"><strong>Fixed-fee audit</strong><span>RAG report and governor pack</span></div>
      <div class="mini__item reveal"><strong>One contract</strong><span>all thirteen service areas</span></div>
    </section>

    <section class="strip">
      <header class="sec-head reveal">
        <p class="eyebrow">The thirteen services</p>
        <h2>Everything we cover, wherever your school is</h2>
      </header>
      <div class="tiles tiles--13">
%s
      </div>
    </section>

%s

    <section class="faq reveal">
      <h2>School IT questions from %s</h2>
%s
    </section>

    <section class="relate">
      <h2>Other areas we cover</h2>
      <div class="tiles">%s</div>
    </section>

    <section class="band band--slim reveal">
      <div>
        <h2>Looking for an honest view of your school's IT?</h2>
        <p>Whether you need new support, an infrastructure upgrade or simply a conversation about where your IT stands &mdash; we're here to help.</p>
      </div>
      <div class="band__btns">
        <a class="btn btn--big" href="contact.html?service=whole-school">Book a consultation</a>
        <a class="btn btn--line btn--line-dark" href="audit-compliance.html">See what an audit includes</a>
      </div>
    </section>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head(l["title"], l["desc"], path=l["slug"] + ".html",
            jsonld=[
                breadcrumb_ld([("Home", ""), ("Areas we cover", "index.html#areas"), ("School IT support in " + l["name"], l["slug"] + ".html")]),
                service_ld("School IT support in " + l["name"], l["desc"], l["slug"] + ".html", area=[l["name"]]),
                faq_ld(l["faq"]),
            ]),
         chrome(l["slug"] + ".html"), l["accent"], l["name"], l["name"], l["lead"], PHONE_HREF, PHONE,
         l["name"], l["intro"], towns, l["name"], li(l["why"]), l["schools"], l["name"],
         tiles, audit_section(), l["name"], faq_items(l["faq"]), others, FOOTER)


def pillar_page(p):
    mine = [s for s in SERVICES if s["pillar"] == p["name"]]
    others = [o for o in PILLAR_PAGES if o["slug"] != p["slug"]]
    tiles = "\n".join(tile_tag(s) for s in mine)
    rel = "\n".join(
        """        <a class="tile" href="%s.html" data-accent="%s">
          <span class="tile__ico"><svg><use href="#i-net"/></svg></span>
          <strong>%s</strong>
          <p>%s</p>
          <span class="tile__more">Explore this pillar &rarr;</span>
        </a>""" % (o["slug"], o["accent"], o["name"], o["lead"])
        for o in others
    )
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html#map">&larr; Back to the school map</a></p>

    <header class="phead reveal in" data-accent="%s">
      <p class="eyebrow">Pillar &middot; %s</p>
      <h1>%s for schools</h1>
      <p class="lead">%s</p>
      <div class="phead__actions">
        <a class="btn btn--solid" href="contact.html">Discuss your requirements</a>
        <a class="btn btn--line" href="index.html#services">See all thirteen services</a>
      </div>
    </header>

    <div class="cols">
      <section class="panel reveal">
        <h2>What this covers</h2>
        <p>%s</p>
      </section>
      <section class="panel panel--soft reveal">
        <h2>What you get</h2>
        <ul class="ticks">%s</ul>
      </section>
    </div>

    <section class="strip">
      <header class="sec-head reveal">
        <p class="eyebrow">Services in this pillar</p>
        <h2>What %s covers on the school map</h2>
      </header>
      <div class="tiles tiles--13">
%s
      </div>
    </section>

%s

    <section class="process process--inline">
      <div class="wrap">
        <header class="sec-head reveal">
          <p class="eyebrow">Our end-to-end service</p>
          <h2>Seven stages, one continuous loop</h2>
          <p class="sec-sub">Every pillar follows the same route from strategy to review &mdash; nothing is handed to a third party.</p>
        </header>
        <ol class="steps">
%s
        </ol>
      </div>
    </section>

    <section class="relate">
      <h2>The other three pillars</h2>
      <div class="tiles">%s</div>
    </section>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head(p["title"], p["desc"], path=p["slug"] + ".html",
            jsonld=[
                breadcrumb_ld([("Home", ""), ("Services", "index.html#services"), (p["name"].replace("&amp;", "&"), p["slug"] + ".html")]),
                service_ld(p["name"].replace("&amp;", "&") + " for schools", p["desc"], p["slug"] + ".html"),
            ]),
         chrome(p["slug"] + ".html"), p["accent"], p["name"], p["name"], p["lead"], p["intro"], li(p["bullets"]),
         p["name"], tiles, audit_section(p["slug"] + ".html"),
         "\n".join(step_tag(i, pr) for i, pr in enumerate(PROCESS)), rel, FOOTER)


def case_page(c):
    NL = "\n"
    did = NL.join(
        """      <article class="did__item reveal">
        <h3>%s</h3>
        <p>%s</p>
      </article>""" % (title, body)
        for title, body in c["did"]
    )
    results = NL.join(
        """      <li class="reveal"><strong>%s</strong><span>%s</span></li>""" % (t, b)
        for t, b in c["results"]
    )
    stats = NL.join(
        """      <div class="stat reveal"><strong>%s</strong><span>%s</span></div>""" % (v, l)
        for v, l in c["stats"]
    )
    services = NL.join(tile_tag(BY_SLUG[x]) for x in c["services"])
    others = NL.join(
        """        <a class="tile" href="%s.html" data-accent="%s">
          <span class="tile__ico"><svg><use href="#i-chart"/></svg></span>
          <strong>%s</strong>
          <p>%s</p>
          <span class="tile__more">Read this case study &rarr;</span>
        </a>""" % (o["slug"], o["accent"], o["name"], o["type"])
        for o in CASES if o["slug"] != c["slug"]
    )
    ld = [
        breadcrumb_ld([("Home", ""), ("Case studies", "index.html#work"), (c["name"], c["slug"] + ".html")]),
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": "%s — %s" % (c["name"], c["type"]),
            "description": c["lead"],
            "image": "%s/%s" % (SITE_ORIGIN, c["image"]),
            "author": {"@id": SITE_ORIGIN + "/#organization"},
            "publisher": {"@id": SITE_ORIGIN + "/#organization"},
            "mainEntityOfPage": canonical(c["slug"] + ".html"),
        },
    ]
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html#work">&larr; All case studies</a></p>

    <header class="case-hero reveal in" data-accent="%s">
      <img src="%s" alt="%s" width="1200" height="800">
      <div class="case-hero__text">
        <p class="eyebrow">Case study &middot; %s</p>
        <h1>%s</h1>
        <p class="lead">%s</p>
        <p class="case-hero__setting">%s</p>
      </div>
    </header>

    <section class="stats">%s</section>

    <section class="panel panel--wide reveal">
      <h2>The situation</h2>
      <p>%s</p>
      <h3>What the school needed</h3>
      <p>%s</p>
    </section>

    <section class="strip">
      <header class="sec-head reveal">
        <p class="eyebrow">What we did</p>
        <h2>The work, in plain terms</h2>
      </header>
      <div class="did">
%s
      </div>
    </section>

    <section class="strip">
      <header class="sec-head reveal">
        <p class="eyebrow">Results &amp; benefits</p>
        <h2>What changed for the school</h2>
      </header>
      <ul class="results">
%s
      </ul>
      <p class="outcome reveal">%s</p>
    </section>

    <section class="strip">
      <header class="sec-head reveal">
        <p class="eyebrow">Services used on this project</p>
        <h2>What this school bought from us</h2>
      </header>
      <div class="tiles tiles--13">
%s
      </div>
    </section>

    <section class="relate">
      <h2>Other case studies</h2>
      <div class="tiles">%s</div>
    </section>

    <section class="band band--slim reveal">
      <div>
        <h2>Want results like these at your school?</h2>
        <p>Tell us what is slowing your school down. We will walk the site, compare it with projects like this one and give you a costed plan.</p>
      </div>
      <div class="band__btns">
        <a class="btn btn--big" href="contact.html?service=whole-school">Book a consultation</a>
        <a class="btn btn--line btn--line-dark" href="audit-compliance.html">See what an audit includes</a>
      </div>
    </section>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("%s | DCAD Case Study" % c["name"],
            "%s: %s" % (c["name"], c["lead"]),
            path=c["slug"] + ".html", jsonld=ld),
         chrome(c["slug"] + ".html"), c["accent"], c["image"], c["name"], c["type"], c["name"],
         c["lead"], c["setting"], stats, c["intro"], c["needed"], did, results, c["outcome"],
         services, others, FOOTER)


def render_blocks(blocks):
    out = []
    i = 0
    while i < len(blocks):
        tag, text = blocks[i]
        if tag == "li":
            items = []
            while i < len(blocks) and blocks[i][0] == "li":
                items.append("          <li>%s</li>" % blocks[i][1])
                i += 1
            out.append("      <ul>\n" + "\n".join(items) + "\n      </ul>")
            continue
        if tag == "blockquote":
            out.append("      <blockquote>%s</blockquote>" % text)
        elif tag in ("h2", "h3", "h4"):
            out.append("      <%s>%s</%s>" % (tag, text, tag))
        else:
            out.append("      <p>%s</p>" % text)
        i += 1
    return "\n".join(out)


def fmt_date(iso):
    if not iso or len(iso) < 10:
        return ""
    months = ["", "January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    try:
        return "%d %s %s" % (int(iso[8:10]), months[int(iso[5:7])], iso[:4])
    except Exception:
        return iso


def post_card(post, big=False):
    cls = "post post--big" if big else "post"
    return """      <a class="%s" href="blog-%s.html">
        <span class="post__meta">%s &middot; %d min read</span>
        <strong>%s</strong>
        <p>%s</p>
        <span class="tile__more">Read the guide &rarr;</span>
      </a>""" % (cls, post["slug"], fmt_date(post.get("date")), post["minutes"], post["title"], post["excerpt"])


def blog_page(post):
    body = render_blocks(post["blocks"])
    others = "\n".join(
        """        <a class="tile" href="%s.html" data-accent="blue">
          <span class="tile__ico"><svg><use href="#i-clip"/></svg></span>
          <strong>%s</strong>
          <p>%s</p>
          <span class="tile__more">Read this guide &rarr;</span>
        </a>""" % ("blog-" + o["slug"], o["title"], o["excerpt"][:112])
        for o in POSTS_SORTED if o["slug"] != post["slug"]
    )
    ld = [
        breadcrumb_ld([("Home", ""), ("Advice & guides", "blog.html"), (post["title"], "blog-" + post["slug"] + ".html")]),
        {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": post["title"],
            "description": post["excerpt"],
            "datePublished": post.get("date") or "",
            "dateModified": post.get("modified") or post.get("date") or "",
            "author": {"@type": "Organization", "name": "dcad limited"},
            "publisher": {"@id": SITE_ORIGIN + "/#organization"},
            "mainEntityOfPage": canonical("blog-" + post["slug"] + ".html"),
            "keywords": "school IT support, DfE cyber standards, filtering and monitoring, KCSIE, Microsoft Intune",
        },
    ]
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="blog.html">&larr; All advice &amp; guides</a></p>

    <article class="article">
      <header class="article__head reveal in">
        <p class="eyebrow">Advice &amp; guides &middot; %s &middot; %d min read</p>
        <h1>%s</h1>
        <p class="lead">%s</p>
      </header>
      <div class="article__body reveal">
%s
      </div>
    </article>

    <aside class="panel panel--navy article__cta reveal">
      <h2>Want this checked at your school?</h2>
      <p>We turn the same guidance into a RAG-rated audit, a costed roadmap and a governor report &mdash; for schools across %s.</p>
      <div class="audit__cta">
        <a class="btn btn--solid" href="contact.html?service=it-audits-and-planning">Book an IT audit</a>
        <a class="btn btn--line btn--line-dark" href="audit-compliance.html">See what an audit includes</a>
      </div>
    </aside>

    <section class="relate">
      <h2>More guides for school leaders</h2>
      <div class="tiles">%s</div>
    </section>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("%s | DCAD School IT Advice" % post["title"], post["excerpt"],
            path="blog-" + post["slug"] + ".html", jsonld=ld,
            image=post.get("image") or "assets/school.webp"),
         chrome("blog.html"), fmt_date(post.get("date")), post["minutes"], post["title"],
         post["excerpt"], body, AREAS_SHORT, others, FOOTER)


def blog_index():
    cards = "\n".join(post_card(p, big=(i == 0)) for i, p in enumerate(POSTS_SORTED))
    ld = [
        breadcrumb_ld([("Home", ""), ("Advice & guides", "blog.html")]),
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": p["title"], "url": canonical("blog-" + p["slug"] + ".html")}
                for i, p in enumerate(POSTS_SORTED)
            ],
        },
    ]
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html">&larr; Back to the school map</a></p>
    <header class="phead reveal in" data-accent="blue">
      <p class="eyebrow">Advice &amp; guides</p>
      <h1>School IT, cyber security &amp; safeguarding guidance</h1>
      <p class="lead">Plain-English guides for headteachers, business managers and safeguarding leads &mdash; written from what we see on site across %s.</p>
    </header>

    <div class="posts">
%s
    </div>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("School IT Advice &amp; Guides | DCAD",
            "Guides for UK school leaders on DfE cyber standards, filtering and monitoring, KCSIE audits, Microsoft Intune and specialist school IT support.",
            path="blog.html", jsonld=ld),
         chrome("blog.html"), AREAS_SHORT, cards, FOOTER)


def blog_section():
    cards = "\n".join(post_card(p) for p in POSTS_SORTED[:3])
    return """    <section class="advice" id="advice">
      <div class="wrap">
        <header class="sec-head reveal">
          <p class="eyebrow">Advice &amp; guides</p>
          <h2>What we write about for school leaders</h2>
          <p class="sec-sub">Practical read-ups on the DfE standards, safeguarding and device management questions we answer every week.</p>
        </header>
        <div class="posts posts--three">
%s
        </div>
        <p class="advice__more reveal"><a class="btn btn--line" href="blog.html">See all %d guides</a></p>
      </div>
    </section>""" % (cards, len(POSTS_SORTED))


def index_page():
    hots = "\n".join(hot_tag(s) for s in SERVICES)
    tiles = "\n".join(tile_tag(s) for s in SERVICES)
    pillars = "\n".join(pillar_tag(p) for p in PILLARS)
    steps = "\n".join(step_tag(i, p) for i, p in enumerate(PROCESS))
    logos = "\n".join("<li>%s</li>" % p for p in PARTNERS)
    cases = "\n".join(case_tag(c) for c in CASES)

    return """%s
%s
<main id="top">

<!-- ============ HERO ============ -->
<section class="hero">
  <div class="hero__bg" aria-hidden="true"><span class="glow glow--a"></span><span class="glow glow--b"></span></div>
  <div class="wrap hero__in">
    <div class="hero__copy reveal">
      <p class="eyebrow eyebrow--hero"><span class="eyebrow--hero__spark" aria-hidden="true"></span>Complete School IT &amp; Digital Services</p>
      <h1>One school. <em>Every IT requirement.</em></h1>
      <p class="lead">A single, trusted partner for your technology, security and governance. Explore the campus below &mdash; every labelled area is something we design, install, manage and protect for schools across Hertfordshire, Essex, Cambridgeshire &amp; London.</p>
      <div class="hero__actions">
        <a class="btn btn--big" href="#map">Explore the school map</a>
        <a class="btn btn--line btn--line-dark" href="contact.html">Request a free consultation</a>
      </div>
      <ul class="hero__facts">
        <li><strong>2003</strong><span>supporting education</span></li>
        <li><strong>13</strong><span>service areas, one partner</span></li>
        <li><strong>50+ yrs</strong><span>combined experience</span></li>
      </ul>
    </div>
    <div class="hero__panel reveal">
      <div class="panel">
        <div class="panel__head">
          <h2>Where we show up in your school</h2>
          <p>Live coverage</p>
        </div>
        <ul class="coverage">
          <li><span class="pip" style="--c:#12b8a6"></span>Classroom &amp; interactive technology</li>
          <li><span class="pip" style="--c:#1f6fd6"></span>Devices, MDM &amp; lifecycle</li>
          <li><span class="pip" style="--c:#7b3ff2"></span>Governance, audits &amp; budgeting</li>
          <li><span class="pip" style="--c:#0ea5b7"></span>Wi-Fi, networking &amp; servers</li>
          <li><span class="pip" style="--c:#e0568a"></span>Gate, door &amp; visitor access</li>
          <li><span class="pip" style="--c:#f59e0b"></span>Safeguarding &amp; web filtering</li>
        </ul>
        <div class="panel__foot">
          <a class="btn btn--solid btn--block" href="%s" target="_blank" rel="noopener">Open the help desk</a>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ============ SCHOOL MAP ============ -->
<section class="how" id="map">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">Explore the school</p>
      <h2>Select any labelled area to discover more</h2>
      <p class="sec-sub">Hover a service and its area lights up on the campus; tap or click it to open the full service page. On a phone, swipe the map sideways and tap a numbered marker.</p>
    </header>

    <div class="mapwrap reveal">
      <div class="map" id="schoolMap">
        <div class="map__inner">
          <img src="assets/school.webp" width="1536" height="1024"
               alt="Cutaway illustration of a school campus with thirteen labelled IT, security and governance service areas">
%s
        </div>
      </div>
      <p class="map-hint"><span class="map-hint__dot"></span> <span id="zoneLabel">Thirteen services, one joined-up view of your site</span></p>
      <p class="map-note">Swipe the map sideways, then tap any numbered marker to open that service.</p>
    </div>
  </div>
</section>

<!-- ============ SERVICES ============ -->
<section class="services services--light" id="services">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">Explore our services</p>
      <h2>Support for every part of your school</h2>
      <p class="sec-sub">The same thirteen areas, in words &mdash; each one has a page explaining what we do, the benefit to your school and where we start.</p>
    </header>
    <div class="tiles tiles--13">
%s
    </div>
  </div>
</section>

<!-- ============ PILLARS ============ -->
<section class="services" id="pillars">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow eyebrow--light">The four pillars</p>
      <h2>Everything under one contract</h2>
      <p class="sec-sub">The thirteen services roll up into four clear commitments &mdash; the structure our engineers work to on site.</p>
    </header>
    <div class="pillars">
%s
    </div>
  </div>
</section>

<!-- ============ IT AUDIT & RAG ============ -->
%s

<!-- ============ AREAS WE COVER ============ -->
%s

<!-- ============ END TO END ============ -->
<section class="process" id="process">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">Our end-to-end service</p>
      <h2>Seven stages, one continuous loop</h2>
      <p class="sec-sub">We stay with you from the first conversation to the annual review &mdash; nothing is handed to a third party.</p>
    </header>
    <ol class="steps">
%s
    </ol>
  </div>
</section>

<!-- ============ ABOUT ============ -->
<section class="about" id="about">
  <div class="wrap about__in">
    <div class="about__copy reveal">
      <p class="eyebrow">Who you see is who you get</p>
      <h2>Run by Darren &amp; Martin &mdash; not a call centre</h2>
      <p>DCAD was set up in 2003 to give schools cost-effective, dependable IT support. Today the two of us still deliver it, bringing more than fifty years of combined experience supporting schools and educational organisations.</p>
      <p>We believe schools value direct relationships, fast support and honest advice &mdash; without sales teams or account managers. When you contact DCAD you speak directly to the people delivering the service.</p>
      <ul class="ticks">
        <li>Education-only specialists: nurseries, primary, secondary, MATs and colleges</li>
        <li>Support across Hertfordshire, Essex, Cambridgeshire &amp; London, remote and on site</li>
        <li>Relationship-based service with named engineers</li>
      </ul>
    </div>
    <aside class="about__card reveal">
      <div class="quote">
        <p>&ldquo;Your school's IT infrastructure is in safe hands. Contact us today for a comprehensive audit or to discuss your next project.&rdquo;</p>
        <span>&mdash; Darren &amp; Martin, DCAD Limited</span>
      </div>
      <div class="about__cta">
        <a class="btn btn--solid" href="%s">Call %s</a>
        <a class="btn btn--line" href="mailto:%s">Email the team</a>
      </div>
    </aside>
  </div>
</section>

<!-- ============ PARTNERS ============ -->
<section class="partners">
  <div class="wrap">
    <header class="sec-head sec-head--center reveal">
      <p class="eyebrow">Our partners</p>
      <h2>Best-in-class technology, sensibly chosen</h2>
    </header>
    <ul class="logos reveal">
%s
    </ul>
  </div>
</section>

<!-- ============ CASE STUDIES ============ -->
<section class="work" id="work">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">Case studies</p>
      <h2>What it looks like in practice</h2>
      <p class="sec-sub">Three schools, three different problems &mdash; each write-up sets out what the school needed, what we did and what changed.</p>
    </header>
    <div class="cases">
%s
    </div>
  </div>
</section>

<!-- ============ CTA BAND ============ -->
<section class="band">
  <div class="wrap band__in reveal">
    <div>
      <h2>Not sure where to start?</h2>
      <p>Begin with a whole-school review. We map every requirement against the thirteen services and hand you a manageable, costed plan.</p>
    </div>
    <div class="band__btns">
      <a class="btn btn--big" href="it-audits-and-planning.html">Explore IT audits</a>
      <a class="btn btn--line btn--line-dark" href="contact.html?service=whole-school">Discuss your requirements &rarr;</a>
    </div>
  </div>
</section>

</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("School IT Support in Herts, Essex, Cambridgeshire &amp; London",
            "DCAD school IT support, cyber security and safeguarding. IT audits with RAG reports for governors, serving Herts, Essex, Cambridgeshire &amp; London since 2003.",
            path="", jsonld=[org_ld(), website_ld()]),
         chrome("index.html#map"), HELPDESK, hots, tiles, pillars, audit_section(), areas_section(), steps,
         PHONE_HREF, PHONE, EMAIL, logos, cases, FOOTER)


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#0a2540"/>
  <text x="32" y="42" text-anchor="middle" font-family="Plus Jakarta Sans,system-ui,sans-serif" font-size="24" font-weight="800" fill="#ffffff">dcad</text>
  <rect x="12" y="49" width="40" height="4" rx="2" fill="#12b8a6"/>
</svg>"""

NOT_FOUND = """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | DCAD School IT Support</title>
<meta name="description" content="Page not found on the DCAD school IT support site. Use the school map, services list or contact page to find what you need.">
<meta name="robots" content="noindex,follow">
<meta property="og:title" content="Page not found | DCAD">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_GB">
<meta name="theme-color" content="#0a2540">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css">
</head>
<body>
<main class="nf">
  <div class="wrap">
    <p class="eyebrow">404</p>
    <h1>We could not find that page</h1>
    <p class="lead">It may have moved. Everything on this site is reachable from the school map, the services list or the contact page.</p>
    <div class="nf__links">
      <a class="btn btn--big" href="index.html">Explore the school map</a>
      <a class="btn btn--line" href="index.html#services">All thirteen services</a>
      <a class="btn btn--line" href="audit-compliance.html">IT audits</a>
      <a class="btn btn--line" href="contact.html">Contact an engineer</a>
    </div>
    <p class="nf__tel">Or call %s &mdash; you will speak to Darren or Martin.</p>
  </div>
</main>
</body>
</html>""" % PHONE


# old Wix paths -> new static paths (301 permanently, so authority transfers)
REDIRECTS = [
    ("/managed-services", "/managed-services.html"),
    ("/technical-infrastructure", "/technical-infrastructure.html"),
    ("/cyber-safeguarding", "/cyber-safeguarding.html"),
    ("/audit-compliance", "/audit-compliance.html"),
    ("/installation-services", "/technical-infrastructure.html"),
    ("/cloud-services", "/technical-infrastructure.html"),
    ("/it-consultancy", "/audit-compliance.html"),
    ("/contact", "/contact.html"),
    ("/hertfordshire-school-it-support", "/hertfordshire-school-it-support.html"),
    ("/essex-school-it-support", "/essex-school-it-support.html"),
    ("/cambridgeshire-school-it-support", "/cambridgeshire-school-it-support.html"),
    ("/london-school-it-support", "/london-school-it-support.html"),
    ("/net-academies-trust", "/net-academies-trust.html"),
    ("/tenterfield-nursery-school", "/tenterfield-nursery-school.html"),
    ("/spellbrook-school", "/spellbrook-school.html"),
    ("/classroom-technology", "/classroom-technology.html"),
    ("/devices-for-learning-and-staff", "/devices-for-learning-and-staff.html"),
    ("/curriculum-and-learning-platforms", "/curriculum-and-learning-platforms.html"),
    ("/wi-fi", "/wi-fi.html"),
    ("/networking-and-infrastructure", "/networking-and-infrastructure.html"),
    ("/it-governance-and-compliance", "/it-governance-and-compliance.html"),
    ("/it-audits-and-planning", "/it-audits-and-planning.html"),
    ("/mdm-and-device-management", "/mdm-and-device-management.html"),
    ("/security-and-access", "/security-and-access.html"),
    ("/safeguarding-and-monitoring", "/safeguarding-and-monitoring.html"),
    ("/support-and-service", "/support-and-service.html"),
    ("/sign-in-and-visitor-management", "/sign-in-and-visitor-management.html"),
    ("/gate-and-entrance-systems", "/gate-and-entrance-systems.html"),
    # town pages that already exist on the live site (build dedicated pages to keep their rankings)
    ("/school-it-support-hatfield", "/hertfordshire-school-it-support.html"),
    ("/school-it-support-welwyn-garden-city", "/hertfordshire-school-it-support.html"),
    ("/school-it-support-stevenage", "/hertfordshire-school-it-support.html"),
    ("/copy-of-hertfordshire", "/hertfordshire-school-it-support.html"),
    # service pages on the live site that fold into the new structure
    ("/data-backup", "/technical-infrastructure.html"),
    ("/dfe-cyber-security-standards-schools", "/cyber-safeguarding.html"),
    ("/inquiry-services-page", "/contact.html"),
    ("/case-studies", "/index.html#work"),
    ("/blog", "/index.html"),
    ("/privacy-policy", "/privacy-policy.html"),
    # school pages we have no new write-up for yet
    ("/buckhursthill-school", "/index.html#work"),
    ("/thomas-willingale-school", "/index.html#work"),
    ("/bentfield-primary-school", "/index.html#work"),
    ("/blog", "/blog.html"),
] + [("/post/" + x["slug"], "/blog-" + x["slug"] + ".html") for x in POSTS]


def all_paths():
    paths = ["index.html"]
    paths += [s["slug"] + ".html" for s in SERVICES]
    paths += [p["slug"] + ".html" for p in PILLAR_PAGES]
    paths += [l["slug"] + ".html" for l in LOCATIONS]
    paths += [c["slug"] + ".html" for c in CASES]
    paths += ["blog.html"] + ["blog-%s.html" % x["slug"] for x in POSTS]
    paths += ["contact.html", "privacy-policy.html"]
    return paths


def sitemap_xml():
    today = __import__("datetime").date.today().isoformat()
    prio = {"index.html": "1.0", "contact.html": "0.8", "audit-compliance.html": "0.9",
            "it-audits-and-planning.html": "0.9"}
    urls = []
    for p in sorted(set(paths for paths in all_paths())):
        path = "" if p == "index.html" else p
        score = prio.get(p, "0.7")
        urls.append("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>"
                    % (canonical(path), today, score))
    return ("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
            "<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n%s\n</urlset>\n"
            % "\n".join(urls))


def robots_txt():
    return ("User-agent: *\nAllow: /\nDisallow: /404.html\n\n"
            "Sitemap: %s\n" % canonical("sitemap.xml"))


def redirects_txt():
    lines = ["# Netlify / Cloudflare Pages 301 redirects (old Wix URL -> new static URL)"]
    lines += ["%s %s 301" % (a, b) for a, b in REDIRECTS]
    return "\n".join(lines) + "\n"


def htaccess_txt():
    body = ["# Apache 301 redirects: keep every existing Google ranking on the old URL",
            "RewriteEngine On", ""]
    for a, b in REDIRECTS:
        body.append("Redirect 301 %s %s" % (a, b))
    body += ["", "# Force the canonical host (adjust if you use the non-www domain)",
             "RewriteCond %{HTTP_HOST} ^dcad\\.co\\.uk [NC]",
             "RewriteRule ^(.*)$ https://www.dcad.co.uk/$1 [R=301,L]", ""]
    return "\n".join(body)


def write(rel, content):
    target = rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
    io.open(target, "w", encoding="utf-8", newline="\n").write(content)


def privacy_page():
    return """%s
%s
<main>
  <div class="wrap page">
    <p class="crumb"><a href="index.html#map">&larr; Back to the school map</a></p>
    <header class="phead reveal in" data-accent="purple">
      <p class="eyebrow">Legal</p>
      <h1>Privacy policy</h1>
      <p class="lead">How dcad limited collects, uses and protects personal information from schools, staff and website visitors.</p>
    </header>

    <div class="cols">
      <section class="panel reveal">
        <h2>What we collect</h2>
        <ul class="ticks">
          <li>Contact details you type into the enquiry form: school, name, role, email and phone</li>
          <li>The message you send us and the service option you select</li>
          <li>Support information needed to diagnose and fix the issue you report</li>
        </ul>
        <h2>How we use it</h2>
        <ul class="ticks">
          <li>To reply to your enquiry and provide the service you have asked for</li>
          <li>To meet our safeguarding, GDPR and contractual obligations to your school</li>
          <li>We do not sell data, and we do not use advertising trackers on this site</li>
        </ul>
      </section>
      <section class="panel panel--soft reveal">
        <h2>Your rights</h2>
        <ul class="ticks">
          <li>Access, correct or delete the personal data we hold about you</li>
          <li>Withdraw consent at any time without affecting the service</li>
          <li>Complain to the Information Commissioner&rsquo;s Office</li>
        </ul>
        <h2>How to reach us</h2>
        <p>Email <a href="mailto:%s">%s</a> or call <a href="%s">%s</a> to request a copy of your data or ask any privacy question.</p>
        <p class="panel__foot-note"><strong>Before publishing:</strong> confirm retention periods, hosting location and any sub-processors with your data protection lead &mdash; this page is a plain-English draft.</p>
      </section>
    </div>
  </div>
</main>

%s
<script src="js/main.js"></script>
</body>
</html>
""" % (head("Privacy Policy | DCAD School IT Support",
            "How dcad limited handles personal data submitted through this website and through our school IT support services.",
            path="privacy-policy.html",
            jsonld=[breadcrumb_ld([("Home", ""), ("Privacy policy", "privacy-policy.html")])]),
         chrome("privacy-policy.html"), EMAIL, EMAIL, PHONE_HREF, PHONE, FOOTER)


def main():
    io.open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\n").write(index_page())
    print("wrote index.html")

    for s in SERVICES:
        write(s["slug"] + ".html", service_page(s))
    print("wrote %d service pages" % len(SERVICES))

    for p in PILLAR_PAGES:
        write(p["slug"] + ".html", pillar_page(p))
    print("wrote %d pillar pages" % len(PILLAR_PAGES))

    for l in LOCATIONS:
        write(l["slug"] + ".html", location_page(l))
    print("wrote %d county pages" % len(LOCATIONS))

    for c in CASES:
        write(c["slug"] + ".html", case_page(c))
    print("wrote %d case studies" % len(CASES))

    write("blog.html", blog_index())
    for x in POSTS:
        write("blog-%s.html" % x["slug"], blog_page(x))
    print("wrote blog index + %d guides" % len(POSTS))

    write("contact.html", contact_page())
    write("privacy-policy.html", privacy_page())

    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    write("assets/favicon.svg", FAVICON)
    write("404.html", NOT_FOUND)
    write("sitemap.xml", sitemap_xml())
    write("robots.txt", robots_txt())
    write("_redirects", redirects_txt())
    write(".htaccess", htaccess_txt())
    print("wrote contact, 404, sitemap.xml, robots.txt, _redirects, .htaccess, favicon")

    write(os.path.join("tools", "services.json"), json.dumps(
        {"services": SERVICES, "pillars": PILLAR_PAGES, "locations": LOCATIONS, "process": PROCESS},
        indent=1, ensure_ascii=False))
    print("wrote tools/services.json")
    print("total pages: %d" % len(all_paths()))


if __name__ == "__main__":
    main()
