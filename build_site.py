#!/usr/bin/env python3
"""Generate the static American Hearts & Home site from recovered public copy."""

from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parent
PHONE_DISPLAY = "470-305-1490"
PHONE_TEL = "+14703051490"
EMAIL = "office@aheartsh.com"
FAX = "(770) 629-4749"
MAIL = "P.O. Box 1821, Hiram, GA 30141"
SITE = "https://aheartsandhome.com"
DEFAULT_FONTS = (
    "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,560;9..144,640"
    "&family=Source+Sans+3:wght@400;600;700&display=swap"
)
HOME_FONTS = (
    "https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700"
    "&family=Source+Serif+4:opsz,wght@8..60,560;8..60,650&display=swap"
)
HOME_SERVICE_NAMES = [
    "Personal Care",
    "Private Duty Nursing",
    "Pediatric (GAPP)",
    "Companion Care",
    "Disability Support",
    "Medicaid Waivers",
]

SERVICES = [
    ("Personal Care", "service-detail/", "Hands-on support with bathing, dressing, mobility, and daily living."),
    ("Private Duty Nursing", "nursing-care/", "Georgia-licensed RNs and LPNs for skilled in-home nursing, 24/7."),
    ("Pediatric (GAPP)", "pediatric-gapp/", "In-home nursing and personal care for children through Georgia’s GAPP program."),
    ("Companion Care", "companion-care/", "Companionship, supervision, meals, and light housekeeping."),
    ("Disability Support", "intellectual-developmental-disabilities/", "Community Living Support through Georgia NOW and COMP waivers."),
    ("Telehealth", "telehealth-services/", "Remote nursing support, education, and follow-up from home."),
    ("Medicaid Waivers", "medicaid-waiver/", "CCSP, SOURCE, NOW, and COMP home care services in Georgia."),
    ("Medicaid Application Help", "medicaid-application-assistance/", "Guidance through Georgia Medicaid and waiver applications."),
    ("Family Caregiver Program", "family-caregiver-program/", "Eligible relatives may be paid to care for a loved one at home."),
]

# Photo or icon for each service card (homepage "Care and nursing services" and Services page "Programs").
# Photos are the agency's own images from aheartsandhome.com, cropped to 3:2 and saved as WebP (800w + 480w).
SERVICE_VISUALS = {
    "Personal Care": ("photo", "personal-care", "A caregiver in blue scrubs helps an older woman on a sofa lift small hand weights."),
    "Private Duty Nursing": ("photo", "private-duty-nursing", "A nurse checks an older woman's blood pressure with a cuff and stethoscope."),
    "Pediatric (GAPP)": ("photo", "pediatric-gapp", "A nurse in American Hearts & Home scrubs sits with a smiling boy who is holding a teddy bear."),
    "Companion Care": ("photo", "companion-care", "A smiling caregiver stands behind an older man with her hands on his shoulders."),
    "Disability Support": ("photo", "disability-support", "A caregiver stands beside an older man seated in a wheelchair on a sunny balcony."),
    "Telehealth": ("icon", "video", ""),
    "Medicaid Waivers": ("photo", "medicaid-waivers", "A caregiver with a stethoscope goes over a clipboard with an older woman on a couch."),
    "Medicaid Application Help": ("icon", "clipboard", ""),
    "Family Caregiver Program": ("photo", "family-caregiver-program", "A family, including a boy in a wheelchair, sits together at a kitchen table."),
}

SERVICE_ICONS = {
    # Simple line icons, brand navy with an orange accent.
    "video": """<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false"><rect x="7" y="12" width="50" height="34" rx="4" fill="none" stroke="#023047" stroke-width="3"/><path d="M24 54h16M32 46v8" fill="none" stroke="#023047" stroke-width="3" stroke-linecap="round"/><circle cx="32" cy="25" r="5" fill="none" stroke="#fb8500" stroke-width="3"/><path d="M22 39c1.5-5 5.5-7.5 10-7.5S40.5 34 42 39" fill="none" stroke="#fb8500" stroke-width="3" stroke-linecap="round"/></svg>""",
    "clipboard": """<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false"><rect x="13" y="10" width="38" height="48" rx="4" fill="none" stroke="#023047" stroke-width="3"/><rect x="23" y="5" width="18" height="9" rx="2.5" fill="#fff" stroke="#023047" stroke-width="3"/><path d="M22 26h20M22 35h20M22 44h11" fill="none" stroke="#023047" stroke-width="3" stroke-linecap="round"/><circle cx="44" cy="46" r="8" fill="#fb8500"/><path d="M40.5 46l2.6 2.6 4.6-5" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>""",
}


def service_media(label, directory):
    kind, name, alt = SERVICE_VISUALS[label]
    if kind == "icon":
        return f'<div class="svc-media svc-media-icon">{SERVICE_ICONS[name]}</div>'
    base = asset(directory, f"assets/img/services/{name}")
    return (
        f'<div class="svc-media"><img src="{base}.webp" '
        f'srcset="{base}-480.webp 480w, {base}.webp 800w" '
        f'sizes="(max-width: 620px) calc(100vw - 2rem), (max-width: 900px) calc(50vw - 2rem), 350px" '
        f'width="800" height="533" loading="lazy" decoding="async" alt="{html.escape(alt)}"></div>'
    )


AREAS = [
    ("Georgia", "ga-services/"),
    ("South Carolina", "sc-services/"),
    ("Tennessee", "about/"),
]


def asset(from_dir: str, path: str) -> str:
    depth = len([p for p in from_dir.split("/") if p])
    return ("../" * depth) + path


def rel(from_dir: str, to_dir: str) -> str:
    if from_dir == to_dir:
        return "./"
    a = [p for p in from_dir.split("/") if p]
    b = [p for p in to_dir.split("/") if p]
    i = 0
    while i < len(a) and i < len(b) and a[i] == b[i]:
        i += 1
    up = "../" * (len(a) - i)
    down = "/".join(b[i:])
    if down:
        return f"{up}{down}/"
    return up or "./"


def nav(from_dir: str, active: str) -> str:
    """Same header as the homepage: Home, Services, About, Service Areas, Careers, phone, Request Care."""

    def item(key, label, href):
        current = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{current}>{label}</a>'

    home_href = rel(from_dir, "")
    return f"""
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav id="site-nav" class="nav site-nav" aria-label="Primary">
      {item("home", "Home", home_href)}
      {item("services", "Services", rel(from_dir, "services/"))}
      {item("about", "About", rel(from_dir, "source/"))}
      {item("areas", "Service Areas", home_href + "#service-areas")}
      {item("careers", "Careers", rel(from_dir, "careers/"))}
    </nav>
    <div class="header-actions">
      <a class="header-phone" href="tel:{PHONE_TEL}">
        <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path fill="currentColor" d="M6.62 10.79a15.05 15.05 0 006.59 6.59l2.2-2.2a1 1 0 011.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.46.57 3.58a1 1 0 01-.25 1.01l-2.2 2.2z"/></svg>
        <span>{PHONE_DISPLAY}</span>
      </a>
      <a class="header-request" href="{rel(from_dir, "contact-us/")}#request">Request Care</a>
    </div>
    """


def footer(from_dir: str, extra_service_links: str = "", extra_caregiver_links: str = "") -> str:
    r = lambda dest: rel(from_dir, dest)
    logo = asset(from_dir, "assets/img/logo.webp")
    service_links = "\n".join(
        f'<li><a href="{r(dest)}">{html.escape(label)}</a></li>' for label, dest, _ in SERVICES[:6]
    )
    return f"""
    <footer class="site-footer">
      <div class="wrap foot-grid">
        <div>
          <img class="foot-logo" src="{logo}" alt="American Hearts &amp; Home">
          <p>American Hearts &amp; Home provides compassionate in-home care services for seniors, individuals with disabilities, and medically fragile children—helping clients live safely, comfortably, and independently at home.</p>
          <p>Proudly serving families across Georgia, South Carolina (new service area), and Tennessee (new service area).</p>
        </div>
        <div>
          <h2>Contact</h2>
          <ul>
            <li><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
            <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li>Fax {FAX}</li>
            <li>{MAIL}</li>
            <li><a href="{r("contact-us/")}">Contact page</a></li>
          </ul>
        </div>
        <div>
          <h2>Services</h2>
          <ul>
            {service_links}
            {extra_service_links}
            <li><a href="{r("services/")}">All services</a></li>
          </ul>
        </div>
        <div>
          <h2>Caregivers &amp; clients</h2>
          <ul>
            <li><a href="{r("careers/")}">Careers</a></li>
            <li><a href="https://aheartsh.caresmartz360.com/v2/caregiver-applicant-form">Apply on CareSmartz360</a></li>
            <li><a href="https://aheartsh.caresmartz360.com">CareSmartz360 caregiver app</a></li>
            <li><a href="https://aheartsh.caresmartz360.com/login.aspx">Caregiver &amp; client portal</a></li>
            <li><a href="https://www.intercom.help/caresmartz/en/collections/959225-caregivers">CareSmartz360 help</a></li>
            <li><a href="https://ameri_bf853.accesstaxforms.com">TaxBandits (payroll)</a></li>
            <li><a href="https://buy.stripe.com/00g4jo4Kh78leB2000">Pay bill</a></li>
            <li><a href="{r("app-privacy/")}">HeartsHQ privacy policy</a></li>
            <li><a href="{r("delete-account/")}">Delete HeartsHQ account</a></li>
            <li><a href="{r("accreditation/")}">Accreditation</a></li>
            <li><a href="{r("faqs/")}">FAQs</a></li>
            {extra_caregiver_links}
          </ul>
        </div>
      </div>
      <div class="wrap legal">
        <span>Copyright © 2026 American Hearts &amp; Home LLC. All rights reserved.</span>
        <a href="{r("app-privacy/")}">HeartsHQ privacy</a>
        <a href="{r("delete-account/")}">Delete account</a>
        <a href="{r("legal/")}">Website legal notice</a>
      </div>
    </footer>
    """


def layout(title, description, directory, active, body, canonical_path=None, body_class="", extra_css="", fonts=None, theme="#023047", navigation=None, footer_html=None) -> str:
    canonical_path = directory if canonical_path is None else canonical_path
    css = asset(directory, "css/styles.css")
    header_css = asset(directory, "css/header.css")
    js = asset(directory, "js/site.js")
    icon = asset(directory, "assets/img/icon.webp")
    og = f"{SITE}/assets/img/logo.png"
    url = SITE + "/" + canonical_path
    if fonts is None:
        fonts = DEFAULT_FONTS
    if navigation is None:
        navigation = nav(directory, active)
    if footer_html is None:
        footer_html = footer(directory)
    extra_head = f'\n  <link rel="stylesheet" href="{asset(directory, extra_css)}">' if extra_css else ""
    shared_header = "" if "page-home" in body_class else f'\n  <link rel="stylesheet" href="{header_css}">'
    body_attr = f' class="{body_class}"' if body_class else ""
    logo = asset(directory, "assets/img/logo.webp")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <link rel="canonical" href="{html.escape(url)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="American Hearts &amp; Home">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(description)}">
  <meta property="og:url" content="{html.escape(url)}">
  <meta property="og:image" content="{og}">
  <meta name="twitter:card" content="summary">
  <meta name="theme-color" content="{theme}">
  <link rel="icon" href="{icon}" type="image/webp">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{html.escape(fonts)}" rel="stylesheet">
  <link rel="stylesheet" href="{css}">{shared_header}{extra_head}
</head>
<body{body_attr}>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="logo" href="{rel(directory, "")}"><img src="{logo}" alt="American Hearts &amp; Home" width="1536" height="1024"></a>
      {navigation}
    </div>
  </header>
  <main id="main">
    {body}
  </main>
  {footer_html}
  <script src="{js}"></script>
</body>
</html>
"""


def write(directory, content, filename="index.html"):
    dest = ROOT / directory / filename if directory else ROOT / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
    return dest


def crumbs(directory, label):
    return f'<p class="crumbs"><a href="{rel(directory, "")}">Home</a> / {html.escape(label)}</p>'


def cta(directory, heading="Ready to talk about care?"):
    return f"""
    <section class="section section-navy">
      <div class="wrap">
        <h2>{html.escape(heading)}</h2>
        <p>Call {PHONE_DISPLAY} or send a message. This website does not store form submissions.</p>
        <div class="actions">
          <a class="btn btn-orange" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
          <a class="btn btn-ghost" href="{rel(directory, "contact-us/")}#request">Request care</a>
        </div>
      </div>
    </section>
    """


NOTE_HOURS = """
<div class="note">
  <strong>Two published schedules do not match.</strong>
  <p>One page lists office hours as Monday–Friday, 8:30 AM – 5:00 PM. The contact page lists Monday–Friday, 9:00 AM – 5:00 PM, with on-call support after hours. Services are described as available 24 hours a day, 7 days a week, including weekends and holidays. Call to confirm today’s coverage.</p>
</div>
"""


def mailto_form(subject, fields_html, intro):
    return f"""
    <form class="form" data-mailto data-subject="{html.escape(subject)}" action="mailto:{EMAIL}" method="post" enctype="text/plain">
      <p class="form-help">{intro}</p>
      {fields_html}
      <p class="form-help">Please do not include medical details, Social Security numbers, insurance numbers, or other private health information. Call {PHONE_DISPLAY} if you need to discuss care needs.</p>
      <button class="btn btn-primary" type="submit">Open email to send</button>
      <p class="form-status" hidden role="status">Your email app should open with this message addressed to {EMAIL}. Nothing is saved on this website. If the email app does not open, call {PHONE_DISPLAY} or email {EMAIL} yourself.</p>
    </form>
    """


CONTACT_FIELDS = """
      <label for="name">Your name</label>
      <input id="name" name="Name" autocomplete="name" required>
      <label for="phone">Phone</label>
      <input id="phone" name="Phone" type="tel" autocomplete="tel" required>
      <label for="email">Email</label>
      <input id="email" name="Email" type="email" autocomplete="email" required>
      <label for="about">I am contacting you about</label>
      <select id="about" name="Topic" required>
        <option value="">Choose one</option>
        <option>Care for myself or a loved one</option>
        <option>Employment</option>
        <option>Partnership information</option>
        <option>HeartsHQ app support</option>
        <option>Something else</option>
      </select>
      <label for="message">Message</label>
      <textarea id="message" name="Message" required></textarea>
"""


APPLY_FIELDS = """
      <label for="name">Your name</label>
      <input id="name" name="Name" autocomplete="name" required>
      <label for="phone">Phone</label>
      <input id="phone" name="Phone" type="tel" autocomplete="tel" required>
      <label for="email">Email</label>
      <input id="email" name="Email" type="email" autocomplete="email" required>
      <label for="locations">Preferred locations</label>
      <input id="locations" name="Preferred locations" required>
      <label for="availability">Availability</label>
      <input id="availability" name="Availability" required>
      <label for="credentials">License or certification, if this role requires one</label>
      <input id="credentials" name="License or certification">
      <label for="message">Experience</label>
      <textarea id="message" name="Experience" required></textarea>
"""


def home_nav() -> str:
    return f"""
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav id="site-nav" class="nav site-nav" aria-label="Primary">
      <a href="./" aria-current="page">Home</a>
      <a href="#services">Services</a>
      <a href="source/">About</a>
      <a href="#service-areas">Service Areas</a>
      <a href="careers/">Careers</a>
    </nav>
    <div class="header-actions">
      <a class="header-phone" href="tel:{PHONE_TEL}">
        <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path fill="currentColor" d="M6.62 10.79a15.05 15.05 0 006.59 6.59l2.2-2.2a1 1 0 011.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.46.57 3.58a1 1 0 01-.25 1.01l-2.2 2.2z"/></svg>
        <span>{PHONE_DISPLAY}</span>
      </a>
      <a class="header-request" href="#request">Request Care</a>
    </div>
    """


def _human_join(parts: list[str]) -> str:
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def home():
    # The homepage quote attributed to "The Johnson Family" is not a confirmed
    # testimonial. It is intentionally omitted here. Do not restore it as a
    # verified review. The original wording still lives on testimonials/index.html.
    by_label = {label: (dest, blurb) for label, dest, blurb in SERVICES}
    cards = "\n".join(
        (
            f'<article class="card svc-card">{service_media(label, "")}'
            f'<div class="svc-body"><h3><a href="{rel("", by_label[label][0])}">{html.escape(label)}</a></h3>'
            f"<p>{html.escape(by_label[label][1])}</p>"
            f'<a class="more" href="{rel("", by_label[label][0])}">Learn more<span class="sr-only"> about {html.escape(label)}</span></a>'
            f"</div></article>"
        )
        for label in HOME_SERVICE_NAMES
    )
    also_links = [
        f'<a href="{rel("", dest)}">{html.escape(label)}</a>'
        for label, dest, _blurb in SERVICES
        if label not in HOME_SERVICE_NAMES
    ]
    also_html = _human_join(also_links)
    footer_services = {"Personal Care", "Private Duty Nursing", "Pediatric (GAPP)", "Companion Care", "Disability Support", "Telehealth"}
    extra_services = "\n".join(
        f'<li><a href="{rel("", dest)}">{html.escape(label)}</a></li>'
        for label, dest, _blurb in SERVICES
        if label not in footer_services
    )
    footer_html = footer("", extra_service_links=extra_services)
    phone_icon = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M6.62 10.79a15.05 15.05 0 006.59 6.59l2.2-2.2a1 1 0 011.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.46.57 3.58a1 1 0 01-.25 1.01l-2.2 2.2z"/></svg>'
    icon_shield = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="none" stroke="currentColor" stroke-width="1.8" d="M12 3.2 19 5.6v6.2c0 4.4-2.9 7.4-7 8.9-4.1-1.5-7-4.5-7-8.9V5.6L12 3.2z"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="m8.5 12.1 2.3 2.3 4.7-5"/></svg>'
    icon_people = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="9" cy="8.2" r="2.3" fill="none" stroke="currentColor" stroke-width="1.8"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M4.6 18.4c.7-2.6 2.4-3.9 4.4-3.9s3.7 1.3 4.4 3.9"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="m16 11.2 1.5 1.5 2.7-3"/></svg>'
    icon_clock = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="7.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M12 8.2V12l2.8 1.8"/></svg>'
    body = f"""
    <section class="hero">
      <div class="wrap hero-grid">
        <div class="hero-copy">
          <h1>Dependable In-Home Care for Every Stage of Life</h1>
          <p class="lede">Personalized nursing, personal care, and Medicaid waiver services. CHAP accredited. Care typically starts within 24–48 hours.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#request">Request Care Today</a>
            <a class="btn btn-secondary" href="tel:{PHONE_TEL}">{phone_icon} Call {PHONE_DISPLAY}</a>
          </div>
          <p class="hero-note">Medicaid and private pay accepted. Background-checked caregivers.</p>
        </div>
        <figure class="hero-photo">
          <img src="assets/img/home-visit.jpg" width="2000" height="1125" fetchpriority="high" alt="A caregiver with a stethoscope sits beside an older woman on a sofa and reviews a clipboard with her.">
        </figure>
      </div>
    </section>
    <section class="trust-bar" aria-label="Why families can feel confident calling">
      <ul class="wrap trust-list">
        <li>
          <a href="accreditation/">
            <img src="assets/img/chap-seal.png" alt="" width="300" height="300">
            <span>CHAP Accredited</span>
          </a>
        </li>
        <li>
          <span class="trust-icon">{icon_shield}</span>
          <span>Licensed</span>
        </li>
        <li>
          <span class="trust-icon">{icon_people}</span>
          <span class="trust-copy">Background-Checked<span>Caregivers</span></span>
        </li>
        <li>
          <span class="trust-icon">{icon_clock}</span>
          <span class="trust-copy">Fast Start of Care<span>24–48 hrs</span></span>
        </li>
      </ul>
    </section>
    <section class="section" id="services">
      <div class="wrap">
        <div class="section-head">
          <div>
            <h2>In-home services</h2>
            <p class="lede">Personal care, private duty nursing, pediatric support, companionship, disability services, and Medicaid waivers — with a plan built around the person at home.</p>
          </div>
          <a class="text-link" href="services/">All services</a>
        </div>
        <div class="svc-grid">{cards}</div>
        <p class="also">Also offered: {also_html}.</p>
        <p class="fine">Medicaid application help is guidance only. American Hearts &amp; Home does not determine Medicaid eligibility and cannot guarantee approval. Eligibility decisions are made by the State of Georgia and applicable Medicaid agencies.</p>
      </div>
    </section>
    <section class="section band-accent" id="get-started">
      <div class="wrap">
        <h2>How to get started</h2>
        <p class="lede">Four steps from the first call to care at home.</p>
        <div class="steps">
          <article class="step"><span>1</span><h3>Contact us</h3><p>Call {PHONE_DISPLAY} or send a message. This website does not store form submissions.</p></article>
          <article class="step"><span>2</span><h3>In-home assessment</h3><p>The agency completes a free assessment.</p></article>
          <article class="step"><span>3</span><h3>Caregiver matching</h3><p>You are matched with a caregiver based on needs and schedule.</p></article>
          <article class="step"><span>4</span><h3>Care begins</h3><p>Usually within 24–48 hours. Timing can also depend on assessments, authorizations, paperwork, and the payer or program.</p></article>
        </div>
      </div>
    </section>
    <section class="section band-white" id="why">
      <div class="wrap">
        <div class="why-intro">
          <div>
            <h2>Why families trust us</h2>
            <p>The CHAP-accredited team delivers personalized care plans that help seniors and individuals with disabilities remain safe, comfortable, and independent at home.</p>
            <p class="kicker">Agency goal</p>
            <blockquote class="goal"><p>“Our goal is to provide compassionate, dependable care that allows every client to live safely and independently at home.”</p><cite>American Hearts &amp; Home</cite></blockquote>
          </div>
          <figure class="why-photo">
            <img src="assets/img/nurse-senior-couch.jpg" width="1333" height="2000" decoding="async" alt="A nurse in scrubs kneels beside an older woman seated on a sofa in a living room.">
          </figure>
        </div>
        <div class="why-points">
          <article class="card"><h3>Structured, supervised care</h3><p>Care is delivered through a coordinated team including RNs, LPNs, CNAs, PCAs, and DSPs, so each client receives the right level of support and ongoing supervision.</p></article>
          <article class="card"><h3>Reliable and consistent support</h3><p>Caregivers are matched to clients to provide safe, comfortable, and uninterrupted care at home. Licensed nurses oversee care plans and assessments.</p></article>
          <article class="card expect">
            <h3>What you can expect</h3>
            <ul class="list">
              <li>Care delivered by a structured team (RN, LPN, CNA, PCA, DSP)</li>
              <li>Caregiver matching based on client needs and schedule</li>
              <li>Ongoing supervision and quality monitoring</li>
              <li>Fast start of care (typically within 24–48 hours)</li>
              <li>Medicaid, GAPP, and private pay accepted</li>
              <li>Licensed and insured</li>
            </ul>
            <p class="fine">Private duty nursing is described as licensed by the Georgia Department of Community Health, Healthcare Facility Regulation Division (HFRD), under Private Home Care Provider permit 033-R-1838. Shifts are staffed by Georgia-licensed RNs and LPNs. <a href="nursing-care/">Read about private duty nursing</a>.</p>
          </article>
        </div>
      </div>
    </section>
    <section class="section" id="service-areas">
      <div class="wrap">
        <h2>Service areas</h2>
        <p class="lede">Communities throughout Georgia, Tennessee, and South Carolina. Service availability varies by county and program.</p>
        <div class="area-grid">
          <article class="card area-card">
            <p class="area-kicker">Georgia</p>
            <h3><a href="ga-services/">Georgia</a></h3>
            <p>Non-medical home care, private duty nursing, pediatric GAPP, and Medicaid waiver services. Family caregiver support is described for Metro Atlanta and North Georgia.</p>
            <a class="more" href="ga-services/">Learn more<span class="sr-only"> about Georgia</span></a>
          </article>
          <article class="card area-card">
            <p class="area-kicker">New service area</p>
            <h3><a href="about/">Tennessee</a></h3>
            <p>Listed as a new service area. Availability varies by county and program.</p>
            <a class="more" href="about/">Learn more<span class="sr-only"> about Tennessee</span></a>
          </article>
          <article class="card area-card">
            <p class="area-kicker">New service area</p>
            <h3><a href="sc-services/">South Carolina</a></h3>
            <p>Listed as a new service area. Availability varies by county and program.</p>
            <a class="more" href="sc-services/">Learn more<span class="sr-only"> about South Carolina</span></a>
          </article>
        </div>
        <p class="fine">Call {PHONE_DISPLAY} to ask about availability in your county.</p>
      </div>
    </section>
    <section class="final-cta" id="request">
      <div class="wrap final-grid">
        <div>
          <h2>Request care today</h2>
          <p>Call or send a short note. Care typically starts within 24–48 hours. Timing can also depend on assessments, authorizations, paperwork, and the payer or program.</p>
          <p>This website does not store form submissions.</p>
          <p class="cta-phone"><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></p>
          <ul class="cta-contact">
            <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li>Fax {FAX}</li>
            <li>{MAIL}</li>
            <li><a href="contact-us/">More contact details</a></li>
          </ul>
        </div>
        <form class="form" data-mailto data-subject="Care request — American Hearts &amp; Home" action="mailto:{EMAIL}" method="post" enctype="text/plain">
          <h3>Send a request</h3>
          <p class="form-help">Sending a message opens your own email app, addressed to {EMAIL}. This website does not store or forward the form. If email is inconvenient, call {PHONE_DISPLAY}.</p>
          <div class="hipaa-note">
            <strong>Please keep health details off this form.</strong>
            Please do not include medical details, Social Security numbers, insurance numbers, or other private health information. Call {PHONE_DISPLAY} if you need to discuss care needs.
          </div>
          <label for="care-name">Your name</label>
          <input id="care-name" name="Name" autocomplete="name" required>
          <label for="care-phone">Phone</label>
          <input id="care-phone" name="Phone" type="tel" autocomplete="tel" inputmode="tel" required>
          <label for="care-email">Email</label>
          <input id="care-email" name="Email" type="email" autocomplete="email" inputmode="email" required>
          <label for="care-about">I am contacting you about</label>
          <select id="care-about" name="Topic" required>
            <option value="">Choose one</option>
            <option>Care for myself or a loved one</option>
            <option>Employment</option>
            <option>Partnership information</option>
            <option>HeartsHQ app support</option>
            <option>Something else</option>
          </select>
          <label for="care-message">Message <span class="optional">(optional)</span></label>
          <textarea id="care-message" name="Message"></textarea>
          <button class="btn btn-primary" type="submit">Email this request</button>
          <p class="form-status" hidden role="status">Your email app should open with this message addressed to {EMAIL}. Nothing is saved on this website. If the email app does not open, call {PHONE_DISPLAY} or email {EMAIL} yourself.</p>
        </form>
      </div>
    </section>
    """
    desc = (
        "Compassionate in-home care across Georgia, Tennessee, and South Carolina. "
        "Personalized nursing, personal care, and Medicaid waiver services. CHAP accredited. "
        f"Care typically starts within 24–48 hours. Call {PHONE_DISPLAY}."
    )
    write(
        "",
        layout(
            "American Hearts & Home | Compassionate in-home care",
            desc,
            "",
            "home",
            body,
            body_class="page-home",
            extra_css="css/home.css",
            fonts=HOME_FONTS,
            theme="#023047",
            navigation=home_nav(),
            footer_html=footer_html,
        ),
    )


def about():
    directory = "source/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "About Us")}
      <p class="kicker">Why choose us</p>
      <h1>Why choose American Hearts &amp; Home</h1>
      <p class="lede">Compassionate care. Professional support. Trusted results.</p>
      <p>At American Hearts &amp; Home, choosing a home care provider is one of the most important decisions a family can make. The mission is to provide compassionate, personalized care that helps individuals remain safe, comfortable, and independent in their own homes.</p>
      <p>Whether you need personal care, skilled nursing, pediatric services, disability support, or assistance navigating Medicaid programs, the team is here to help every step of the way.</p>
    </div></section>
    <section class="section">
      <div class="wrap split">
        <img src="{asset(directory, "assets/img/home-visit.jpg")}" alt="A clinician with a stethoscope reviews a clipboard with an older woman seated on a couch.">
        <div>
          <h2>Why families choose us</h2>
          <p>Every person deserves exceptional care in the comfort of their own home. Caregivers and licensed healthcare professionals help clients remain safe, independent, and confident every day.</p>
          <p>As a CHAP accredited home care provider, the agency meets nationally recognized standards for quality, safety, and excellence. Families are told they can expect dependable care, personalized service plans, and responsive communication.</p>
          <p>Support may be a few hours each week or more comprehensive in-home care.</p>
          <img src="{asset(directory, "assets/img/chap-seal.png")}" alt="CHAP accreditation seal" style="width:120px">
        </div>
      </div>
    </section>
    <section class="section section-cream"><div class="wrap">
      <h2>Our commitment</h2>
      <ul class="checks">
        <li>CHAP accredited provider</li>
        <li>Licensed and insured</li>
        <li>Background-checked caregivers</li>
        <li>Skilled nursing and personal care</li>
        <li>Pediatric, adult, and disability support</li>
        <li>Medicaid and private pay accepted</li>
        <li>Personalized care plans</li>
        <li>Fast start of services</li>
        <li>Family-centered care</li>
      </ul>
      <h2>A promise, in the agency’s words</h2>
      <p>Every client is treated with dignity, respect, and compassion. The goal is dependable care that enhances quality of life while giving families peace of mind.</p>
      <div class="note">
        <strong>Georgia private home care permit, from the nursing page.</strong>
        <p>Private duty nursing is described as licensed by the Georgia Department of Community Health, Healthcare Facility Regulation Division (HFRD), under Private Home Care Provider permit 033-R-1838. Shifts are staffed by Georgia-licensed RNs and LPNs.</p>
      </div>
      <p>Call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> to schedule a free consultation.</p>
    </div></section>
    {cta(directory, "Request services today")}
    """
    desc = "American Hearts & Home is a CHAP-accredited home care provider offering personal care, nursing, pediatric services, and Medicaid support. Call 470-305-1490."
    write(directory, layout("About Us | American Hearts & Home", desc, directory, "about", body))


def services():
    directory = "services/"
    roles = [
        ("CNA", "Certified Nursing Assistants (CNA)", "CNAs provide hands-on care with additional clinical support.", "Personal care", "service-detail/"),
        ("PCA", "Personal Care Assistants (PCA)", "PCAs assist with daily living activities while promoting independence.", "Personal care", "service-detail/"),
        ("DSP", "Direct Support Professionals (DSP)", "DSPs support individuals with developmental disabilities and independence skills.", "Disability support", "intellectual-developmental-disabilities/"),
        ("<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M12 20.5s-7.5-4.6-7.5-10A4.2 4.2 0 0 1 12 7.9a4.2 4.2 0 0 1 7.5 2.6c0 5.4-7.5 10-7.5 10z\" fill=\"none\" stroke=\"#023047\" stroke-width=\"2\" stroke-linejoin=\"round\"/></svg>", "Companion care", "Social interaction and emotional support for clients who need supervision and companionship.", "Companion care", "companion-care/"),
        ("RN", "Registered Nurse (RN)", "RNs provide advanced clinical care and oversight so clients receive services at home.", "Nursing care", "nursing-care/"),
        ("LPN", "Licensed Practical Nurse (LPN)", "LPNs provide skilled nursing care under the supervision of a Registered Nurse or physician.", "Nursing care", "nursing-care/"),
    ]
    role_items = "\n".join(
        f'''<li class="role-item"><span class="role-badge" aria-hidden="true">{abbr}</span><div class="role-text"><h3>{html.escape(title)}</h3><p>{html.escape(desc)}</p></div><a class="role-link" href="../{dest}">{html.escape(link)}</a></li>'''
        for abbr, title, desc, link, dest in roles
    )
    cards = "\n".join(
        f'<article class="card svc-card">{service_media(label, directory)}<div class="svc-body"><h3><a href="../{dest}">{html.escape(label)}</a></h3><p>{html.escape(blurb)}</p></div></article>'
        for label, dest, blurb in SERVICES
    )
    hero_base = asset(directory, "assets/img/services/services-hero")
    body = f"""
    <section class="page-hero page-hero-split"><div class="wrap page-hero-grid">
      <div>
        {crumbs(directory, "Services")}
        <h1>Our services</h1>
        <p class="lede">Trained caregivers include Registered Nurses (RN), Licensed Practical Nurses (LPN), CNAs, PCAs, DSPs, and companion caregivers.</p>
        <div class="actions"><a class="btn btn-primary" href="../contact-us/#request">Request care</a></div>
      </div>
      <div class="page-hero-photo">
        <img src="{hero_base}.webp" srcset="{hero_base}-480.webp 480w, {hero_base}.webp 800w" sizes="(max-width: 900px) calc(100vw - 2rem), 420px" width="800" height="1000" alt="A nurse in blue scrubs sits on a sofa with an older man and offers him a glass of water and a pill bottle.">
      </div>
    </div></section>
    <section class="section section-cream"><div class="wrap"><h2>Programs</h2><div class="svc-grid">{cards}</div></div></section>
    <section class="section"><div class="wrap"><h2>Care team</h2><ul class="role-list">{role_items}</ul></div></section>
    {cta(directory)}
    """
    desc = "Home care services from American Hearts & Home include personal care, private duty nursing, pediatric GAPP, companion care, disability support, telehealth, and Medicaid waiver help."
    write(directory, layout("Services | American Hearts & Home", desc, directory, "services", body))


def personal_care():
    directory = "service-detail/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Personal Care")}
      <h1>Personal care</h1>
      <p class="lede">Personalized support. Professional oversight. Peace of mind.</p>
      <p>American Hearts &amp; Home provides professional in-home care services in Georgia designed to help seniors and individuals maintain independence while receiving the support they need every day.</p>
    </div></section>
    <section class="section"><div class="wrap split">
      <img src="{asset(directory, "assets/img/home-visit.jpg")}" alt="A clinician with a stethoscope reviews a clipboard with an older woman seated on a couch.">
      <div class="prose">
        <h2>Personal care services</h2>
        <p>Trained caregivers provide personalized, non-medical assistance. Every care plan is customized to the client’s needs, preferences, and daily routine.</p>
        <h3>Personal hygiene and bathing</h3>
        <p>Assistance with bathing, grooming, dressing, oral hygiene, and personal care while promoting dignity and independence.</p>
        <h3>Meal preparation and nutrition</h3>
        <p>Preparation of nutritious meals, assistance with feeding when appropriate, hydration reminders, and support for dietary preferences or physician-directed meal plans.</p>
        <h3>Light housekeeping and laundry</h3>
        <p>Light housekeeping, laundry, linen changes, organizing living spaces, and maintaining a clean, safe home environment.</p>
        <h3>Mobility and transfer assistance</h3>
        <p>Support with walking, transferring, repositioning, wheelchair assistance, and fall prevention.</p>
        <h3>Medication reminders</h3>
        <p>Reminders to take prescribed medications on schedule. Caregivers do not administer medications unless permitted by state regulations and agency policy.</p>
        <h3>Companionship and emotional support</h3>
        <p>Conversation, recreational activities, social engagement, and emotional support.</p>
        <h3>Dementia and memory care</h3>
        <p>Dementia-trained caregivers provide structured routines, emotional support, and companionship so clients can feel safe, comfortable, and engaged at home.</p>
        <h3>Care oversight</h3>
        <ul class="list">
          <li>Oversight by a dedicated nurse manager</li>
          <li>Ongoing care plan reviews and adjustments</li>
          <li>Early identification of changes in condition</li>
        </ul>
      </div>
    </div></section>
    {cta(directory, "Get started with personal care")}
    """
    desc = "Personal care in Georgia from American Hearts & Home includes bathing, meals, mobility, medication reminders, companionship, and nurse oversight."
    write(directory, layout("Personal Care | American Hearts & Home", desc, directory, "services", body))


def nursing():
    directory = "nursing-care/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Private Duty Nursing")}
      <h1>Private duty nursing (RN/LPN)</h1>
      <p>American Hearts &amp; Home provides skilled private duty nursing in the home for adults and children, including pediatric nursing through Georgia’s GAPP program. Every shift is staffed by Georgia-licensed Registered Nurses (RNs) and Licensed Practical Nurses (LPNs).</p>
      <p>The agency states that it is CHAP accredited and licensed by the Georgia Department of Community Health, Healthcare Facility Regulation Division (HFRD), under Private Home Care Provider permit 033-R-1838. Nursing care is available 24/7 and is covered by Medicaid, commercial insurance, and private pay.</p>
    </div></section>
    <section class="section"><div class="wrap prose">
      <h2>Skilled nursing at home</h2>
      <p>Licensed nurses develop individualized care plans with physicians, families, and other healthcare providers. Care may follow surgery, a chronic illness, or the needs of a medically fragile child.</p>
      <h3>Skilled nursing services</h3>
      <ul class="list">
        <li>Wound care and dressing changes, including assessment and monitoring</li>
        <li>Tracheostomy and ventilator care, including suctioning and respiratory monitoring</li>
        <li>Tube feeding and catheter care: PEG tubes, G-tubes, NG tubes, urinary catheters, and ostomy care, plus family education</li>
        <li>Chronic disease management, including diabetes, heart disease, COPD, and stroke recovery</li>
        <li>Medication management and administration, injections, reconciliation, and education</li>
        <li>Post-operative care after surgery or hospitalization</li>
      </ul>
      <h3>Who can benefit?</h3>
      <ul class="list">
        <li>People recovering after surgery or hospitalization</li>
        <li>People with chronic conditions that need ongoing nursing</li>
        <li>People who need medication administration or injections</li>
        <li>People who need wound or ostomy care</li>
        <li>People with feeding tubes or tracheostomies</li>
        <li>Children who need pediatric private-duty nursing</li>
        <li>People who want to avoid unnecessary hospital or facility stays</li>
      </ul>
    </div></section>
    {cta(directory, "Get started with nursing care")}
    """
    desc = "Private duty nursing from American Hearts & Home is staffed by Georgia-licensed RNs and LPNs, including GAPP pediatric nursing. Permit 033-R-1838."
    write(directory, layout("Private Duty Nursing | American Hearts & Home", desc, directory, "services", body))


def companion():
    directory = "companion-care/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Companion Care")}
      <h1>Companion care</h1>
      <p class="lede">Meaningful support for everyday living at home.</p>
      <p>Companion care services in Georgia are described as connection, engagement, and reassurance for someone who is spending more time alone. A caregiver visit can help a person remain safe and supported at home.</p>
      <h2>What companion care includes</h2>
      <ul class="list">
        <li>Friendly conversation and emotional support</li>
        <li>Activities such as games, hobbies, walks, and outings</li>
        <li>Meal preparation and light housekeeping</li>
        <li>Medication reminders</li>
        <li>Safety supervision and wellness checks</li>
        <li>Transportation for errands and appointments, when applicable</li>
      </ul>
      <h2>If needs change</h2>
      <p>The agency says support can move to personal care, including bathing and grooming, dressing and hygiene, mobility and transfers, and hands-on help.</p>
      <h2>Why families choose this care</h2>
      <ul class="list">
        <li>Home care provider in Georgia</li>
        <li>Compassionate, reliable caregivers</li>
        <li>Personalized care plans</li>
        <li>Flexible scheduling</li>
        <li>Focus on dignity, independence, and quality of life</li>
      </ul>
    </div></section>
    {cta(directory, "Get started with companion care")}
    """
    desc = "Companion care in Georgia includes conversation, activities, meals, light housekeeping, medication reminders, and safety supervision."
    write(directory, layout("Companion Care | American Hearts & Home", desc, directory, "services", body))


def gapp():
    directory = "pediatric-gapp/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Pediatric (GAPP)")}
      <h1>Pediatric (GAPP) services</h1>
      <p class="lede">Compassionate pediatric care at home.</p>
      <p>American Hearts &amp; Home provides skilled pediatric home care through Georgia’s Georgia Pediatric Program (GAPP). The agency works with children and families on nursing and personal care that supports health, safety, and quality of life at home.</p>
      <p>Services are provided throughout Georgia. The team partners with physicians, caregivers, and families on a plan for each child.</p>
      <h2>Skilled nursing through GAPP</h2>
      <ul class="list">
        <li>Medication administration</li>
        <li>Tracheostomy care</li>
        <li>Ventilator support</li>
        <li>Feeding tube care</li>
        <li>Seizure monitoring</li>
        <li>Respiratory treatments</li>
        <li>Disease management</li>
        <li>Health assessments</li>
      </ul>
      <h2>Personal care support</h2>
      <ul class="list">
        <li>Assistance with daily living activities</li>
        <li>Mobility assistance</li>
        <li>Personal hygiene support</li>
        <li>Supervision and safety monitoring</li>
        <li>Family caregiver relief</li>
      </ul>
      <h2>Who qualifies?</h2>
      <p>Children may qualify for GAPP services if they:</p>
      <ul class="list">
        <li>Are under the age of 21</li>
        <li>Have Georgia Medicaid</li>
        <li>Have a medical condition requiring ongoing care</li>
        <li>Meet Georgia Pediatric Program eligibility requirements</li>
        <li>Have physician-authorized services</li>
      </ul>
      <p>The team can explain the program, available services, and the referral process. Call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
    </div></section>
    {cta(directory, "Ask about GAPP")}
    """
    desc = "Pediatric home care through Georgia’s GAPP program, including skilled nursing and personal care for children with Georgia Medicaid."
    write(directory, layout("Pediatric GAPP | American Hearts & Home", desc, directory, "services", body))


def idd():
    directory = "intellectual-developmental-disabilities/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Disability Support")}
      <h1>Intellectual and developmental disabilities services in Georgia</h1>
      <p class="lede">Support that promotes independence and community living.</p>
      <p>Personalized IDD services in Georgia help people live safely and independently at home and in the community. Direct Support Professionals work with individuals and families on daily living, personal growth, and community engagement.</p>
      <h2>Waiver programs</h2>
      <ul class="list">
        <li>NOW Waiver (New Options Waiver)</li>
        <li>COMP Waiver (Comprehensive Supports Waiver)</li>
      </ul>
      <p>Services follow each person’s goals, abilities, and Individual Service Plan (ISP).</p>
      <h2>Community Living Support</h2>
      <ul class="list">
        <li>Daily living and personal care assistance</li>
        <li>Community integration and social engagement</li>
        <li>Skill-building and independence training</li>
        <li>Behavioral and routine support</li>
        <li>Transportation assistance and community outings</li>
        <li>Safety supervision and wellness monitoring</li>
      </ul>
    </div></section>
    {cta(directory, "Ask about IDD services")}
    """
    desc = "Georgia IDD support from American Hearts & Home includes Community Living Support through the NOW and COMP waivers."
    write(directory, layout("Disability Support | American Hearts & Home", desc, directory, "services", body))


def telehealth():
    directory = "telehealth-services/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Telehealth")}
      <h1>Telehealth services</h1>
      <p class="lede">Healthcare support from home.</p>
      <p>Telehealth lets individuals and families connect with healthcare professionals remotely for assessments, education, care coordination, and follow-up without traveling.</p>
      <h2>Virtual nursing support</h2>
      <ul class="list">
        <li>Health assessments and wellness checks</li>
        <li>Chronic disease education</li>
        <li>Diabetes management support</li>
        <li>Blood pressure monitoring guidance</li>
        <li>Medication review and education</li>
        <li>Care coordination</li>
        <li>Caregiver education and support</li>
        <li>Follow-up wellness visits</li>
      </ul>
      <h2>Benefits listed by the agency</h2>
      <ul class="list">
        <li>Access care from home</li>
        <li>Reduce travel and transportation barriers</li>
        <li>Faster access to healthcare guidance</li>
        <li>Convenient scheduling</li>
        <li>Ongoing health monitoring</li>
        <li>Communication with healthcare professionals</li>
      </ul>
      <h2>Who may benefit</h2>
      <ul class="list">
        <li>People with chronic health conditions</li>
        <li>People who need ongoing nursing support</li>
        <li>People who have difficulty traveling to appointments</li>
        <li>Caregivers who need education and training</li>
        <li>People who need follow-up after hospitalization</li>
        <li>People who want access to healthcare professionals from home</li>
      </ul>
      <p>Call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> to ask about a telehealth appointment.</p>
      <div class="note"><strong>Placeholder.</strong> The previous telehealth page also showed an empty heading, “Services We Provide Under CCSP,” with no CCSP services listed under it. Those details were not published, so they are not invented here.</div>
    </div></section>
    {cta(directory, "Request a telehealth conversation")}
    """
    desc = "Telehealth from American Hearts & Home includes virtual nursing support, chronic disease education, medication review, and caregiver education."
    write(directory, layout("Telehealth | American Hearts & Home", desc, directory, "services", body))


def waiver():
    directory = "medicaid-waiver/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Georgia Waiver Programs")}
      <h1>Medicaid waiver home care in Georgia</h1>
      <p class="lede">Care at home for people who qualify for a Georgia Medicaid waiver.</p>
      <p>American Hearts &amp; Home provides Medicaid waiver home care in Georgia and says qualified clients can receive care at home at little to no cost. The team guides families through the process.</p>
      <div class="note"><strong>About the short assessment.</strong> The previous page asked visitors to complete a short assessment so a Medicaid specialist could call. The assessment questions were not available as readable text, so this page does not recreate that quiz. Call {PHONE_DISPLAY} or use the contact form, and do not send private health details by email.</div>
      <h2>EDWP — CCSP and SOURCE</h2>
      <p>Personal Support Services (PSS/PSSX) for clients enrolled in:</p>
      <ul class="list">
        <li>Community Care Services Program (CCSP)</li>
        <li>SOURCE Program</li>
      </ul>
      <p>Services include bathing, grooming, and dressing; meal preparation and light housekeeping; mobility and transfers; medication reminders; and safety monitoring.</p>
      <h2>IDD waivers — NOW and COMP</h2>
      <p>Community Living Support under the NOW Waiver (New Options Waiver) and COMP Waiver (Comprehensive Supports Waiver):</p>
      <ul class="list">
        <li>Daily living and life skills support</li>
        <li>Community integration and engagement</li>
        <li>Behavioral and routine support</li>
        <li>Goal-focused care aligned with the Individual Service Plan (ISP)</li>
      </ul>
      <h2>Who qualifies?</h2>
      <p>Eligibility typically includes:</p>
      <ul class="list">
        <li>Active Georgia Medicaid coverage</li>
        <li>A medical or functional need for assistance</li>
        <li>Enrollment in a waiver program (EDWP, CCSP, SOURCE, NOW, or COMP)</li>
        <li>Physician or state approval for services</li>
      </ul>
    </div></section>
    {cta(directory, "Ask about waiver services")}
    """
    desc = "Georgia Medicaid waiver home care through CCSP, SOURCE, NOW, and COMP. American Hearts & Home helps families understand eligibility. Call 470-305-1490."
    write(directory, layout("Georgia Waiver Programs | American Hearts & Home", desc, directory, "services", body))


def medicaid_help():
    directory = "medicaid-application-assistance/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Medicaid Application Assistance")}
      <h1>Medicaid application assistance</h1>
      <p>American Hearts &amp; Home helps Georgia seniors, adults with disabilities, and families navigate the Medicaid application process. That includes first-time Medicaid applications and home care through CCSP, SOURCE, EDWP, NOW/COMP, or GAPP.</p>
      <h2>How the agency helps</h2>
      <ul class="list">
        <li>Guidance through the Georgia Medicaid application process</li>
        <li>Assistance accessing the Georgia Gateway portal</li>
        <li>Information about CCSP, SOURCE, EDWP, NOW/COMP, and GAPP</li>
        <li>Help identifying required documentation</li>
        <li>Coordination with case managers and referral sources</li>
        <li>Home care service planning after approval</li>
      </ul>
      <div class="note"><strong>Disclaimer, from the agency.</strong> American Hearts &amp; Home provides application guidance and support. It does not determine Medicaid eligibility and cannot guarantee approval. Eligibility decisions are made by the State of Georgia and applicable Medicaid agencies.</div>
      <p>Call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
      <p><a class="btn btn-primary" href="https://hq.aheartsandhome.com/medicaid-application-assistance">Start the online application</a></p>
      <p class="form-help">That link is the agency’s existing application page at hq.aheartsandhome.com. It is not hosted with this website. Do not submit medical or identity documents on this static site.</p>
    </div></section>
    {cta(directory)}
    """
    desc = "Help applying for Georgia Medicaid and waiver programs including CCSP, SOURCE, EDWP, NOW/COMP, and GAPP. Eligibility is decided by the state."
    write(directory, layout("Medicaid Application Assistance | American Hearts & Home", desc, directory, "services", body))


def family():
    directory = "family-caregiver-program/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Family Caregiver Program")}
      <h1>Can family members get paid?</h1>
      <p>If a loved one qualifies for a Georgia Medicaid waiver program, a family member may be eligible to become their paid caregiver and continue care at home.</p>
      <p>American Hearts &amp; Home helps families understand eligibility, complete hiring, and receive training and support.</p>
      <h2>Who may qualify?</h2>
      <ul class="list">
        <li>Adult children</li>
        <li>Brothers and sisters</li>
        <li>Grandchildren</li>
        <li>Nieces and nephews</li>
        <li>Other relatives</li>
      </ul>
      <div class="note"><strong>Please note, from the agency.</strong> Eligibility is determined by Georgia Medicaid program rules. Spouses, parents of minor children, and legal guardians are generally not eligible to receive payment for providing these services.</div>
      <h2>What the agency highlights</h2>
      <ul class="list">
        <li>Keep a loved one at home instead of a nursing facility when that is appropriate</li>
        <li>Eligible family members may earn income for care they provide through approved Georgia Medicaid waiver programs</li>
        <li>Orientation, continuing education, and guidance from nurses and office staff</li>
        <li>An individualized care plan</li>
        <li>Help with onboarding, scheduling, and care coordination</li>
      </ul>
      <p>The family caregiver page also describes American Hearts &amp; Home as a licensed, insured, and accredited provider serving families throughout Metro Atlanta and North Georgia, and lists:</p>
      <ul class="checks">
        <li>Licensed and insured</li>
        <li>CHAP accredited</li>
        <li>Medicaid waiver provider</li>
        <li>Competitive caregiver pay</li>
        <li>Flexible scheduling</li>
        <li>RN clinical oversight</li>
        <li>Ongoing caregiver training</li>
        <li>Personalized care plans</li>
        <li>Local Georgia team</li>
        <li>Free eligibility consultation</li>
      </ul>
      <p class="form-help">“Competitive caregiver pay” is the agency’s phrase. A dollar amount for this program was not published. Two part-time caregiver shifts on the careers page were listed at $15 an hour.</p>
    </div></section>
    {cta(directory, "Schedule a free consultation")}
    """
    desc = "Georgia families may be able to become paid caregivers through a Medicaid waiver. Spouses, parents of minor children, and legal guardians are generally not eligible."
    write(directory, layout("Family Caregiver Program | American Hearts & Home", desc, directory, "services", body))


def area_page(directory, active, title, h1, paragraphs, placeholder):
    paras = "\n".join(f"<p>{p}</p>" for p in paragraphs)
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, title)}
      <h1>{h1}</h1>
      {paras}
      <div class="note"><strong>Placeholder.</strong> {placeholder}</div>
      <p><a class="btn btn-primary" href="{rel(directory, "contact-us/")}#request">Ask about availability</a></p>
    </div></section>
    {cta(directory)}
    """
    desc = f"{title} home care from American Hearts & Home. Service availability varies by county and program. Call {PHONE_DISPLAY}."
    write(directory, layout(f"{title} | American Hearts & Home", desc, directory, active, body))


def areas():
    area_page(
        "ga-services/",
        "areas",
        "Georgia Services",
        "Georgia services",
        [
            "American Hearts &amp; Home provides non-medical home care, private duty nursing, and Medicaid waiver services in Georgia. The family caregiver page says the agency serves families throughout Metro Atlanta and North Georgia.",
            "Published Georgia programs include personal care, companion care, private duty nursing by Georgia-licensed RNs and LPNs, pediatric GAPP, IDD support through NOW and COMP, and waiver services through CCSP, SOURCE, and EDWP.",
            "Private duty nursing is described as licensed by the Georgia Department of Community Health, Healthcare Facility Regulation Division, under Private Home Care Provider permit 033-R-1838.",
            "The careers page listed part-time caregiver shifts in Newnan and Ellijay. Those are job listings, not a full map of where care is offered.",
            "The FAQ says service availability varies by county and program.",
        ],
        "The previous Georgia Services page was an unfinished website template. It did not publish a county list. A county list is not invented here.",
    )
    area_page(
        "sc-services/",
        "areas",
        "South Carolina",
        "South Carolina",
        [
            "The site footer lists South Carolina as a new service area. The homepage says the agency provides non-medical home care, private duty nursing, and Medicaid waiver services throughout Georgia, Tennessee, and South Carolina.",
            "The FAQ says the agency serves communities throughout South Carolina and that availability varies by county and program.",
            "Careers materials say some roles are offered in Georgia, Tennessee, and South Carolina.",
        ],
        "The previous South Carolina page was an unfinished template with sample text, sample staff names, and empty statistics. None of that is republished. Specific South Carolina counties, programs, and licenses were not published.",
    )
    area_page(
        "about/",
        "areas",
        "Tennessee",
        "Tennessee",
        [
            "The site footer lists Tennessee as a new service area. The homepage says services are provided throughout Tennessee as well as Georgia and South Carolina.",
            "The FAQ says the agency serves communities throughout Tennessee and that availability varies by county and program.",
            "This address, /about/, was titled “Tennessee Personal Care” on the previous site. About the agency itself is on <a href=\"../source/\">About Us</a>.",
        ],
        "The previous Tennessee page was an unfinished template. Specific Tennessee counties, programs, and licenses were not published.",
    )


def accreditation():
    directory = "accreditation/"
    body = f"""
    <section class="page-hero"><div class="wrap split">
      <div class="prose">
        {crumbs(directory, "Accreditation")}
        <h1>CHAP accredited home care</h1>
        <p class="lede">Nationally recognized. Independently verified.</p>
        <p>CHAP (Community Health Accreditation Partner) is described by the agency as one of the nation’s leading independent accrediting organizations for home health, hospice, and home care providers. For more than 50 years, CHAP has evaluated healthcare organizations against national standards for quality, safety, and operational excellence.</p>
        <p>The agency says earning CHAP accreditation means a comprehensive review of clinical practices, policies, staff qualifications, patient safety protocols, and quality improvement. American Hearts &amp; Home presents its CHAP accreditation as a commitment to compassionate, ethical, and high-quality care.</p>
      </div>
      <img src="{asset(directory, "assets/img/chap-seal.png")}" alt="CHAP accreditation seal" style="max-width:280px;margin-inline:auto">
    </div></section>
    <section class="section"><div class="wrap prose">
      <h2>What the agency says this means</h2>
      <ul class="list">
        <li>CHAP accreditation is voluntary.</li>
        <li>It is not a one-time achievement. Accredited organizations must keep meeting standards and take part in ongoing quality improvement.</li>
        <li>CHAP evaluates agencies using nationally recognized healthcare standards.</li>
        <li>Families are told they can expect high standards of quality and safety, compliance with state and national healthcare requirements, trained and supervised caregivers, continuous quality improvement, ethical and client-centered care, and professionalism.</li>
      </ul>
      <p>American Hearts &amp; Home says it voluntarily pursued CHAP accreditation to show a commitment to excellence and to care that meets nationally recognized standards.</p>
      <p>Questions about accreditation, services, Medicaid waiver programs, or caregiving can be sent from the <a href="{rel(directory, "contact-us/")}">contact page</a> or by calling <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
    </div></section>
    """
    desc = "American Hearts & Home states that it is CHAP accredited. CHAP reviews home care providers against national standards for quality and safety."
    write(directory, layout("CHAP Accreditation | American Hearts & Home", desc, directory, "accreditation", body))


def faqs():
    directory = "faqs/"
    items = [
        ("What home care services do you provide?", "American Hearts & Home provides in-home care for children, adults, and seniors. Services include personal care, companion care, respite care, skilled nursing, pediatric home care (GAPP), Community Living Support (CLS), Community Access Individual (CAI), and Medicaid waiver services."),
        ("Which areas do you serve?", "Communities throughout Georgia, Tennessee, and South Carolina. Service availability varies by county and program."),
        ("Do you accept Medicaid?", "Yes. Programs named on the FAQ page are CCSP, SOURCE, NOW/COMP, GAPP, private pay, and long-term care insurance where applicable. The team can help if you are unsure which program fits."),
        ("How do I know if I qualify?", "Eligibility depends on age, medical needs, insurance coverage, and the type of services. The agency offers a free consultation."),
        ("How quickly can services begin?", "The homepage says care can begin within 24–48 hours. The FAQ says that after assessments, authorizations, and paperwork, services can often begin within a few days, and the timeline depends on the payer and program."),
        ("Can I choose my caregiver?", "The agency says yes. Caregivers are matched to care needs, schedule, personality, and preferences, and the match can be changed if needs change."),
        ("Are caregivers screened and trained?", "The FAQ says all caregivers undergo background checks, reference verification, and required training before working with clients, plus ongoing education and supervision."),
        ("Do you provide evenings and weekends?", "Depending on program approval and caregiver availability: daytime, evening, overnight, weekend, and holiday services. The footer also says services are available 24 hours a day, 7 days a week."),
        ("How do I get started?", "Contact the agency, schedule a free consultation, complete the assessment and paperwork, receive a personalized care plan, then be matched with a caregiver."),
        ("How can I contact you?", f"Call {PHONE_DISPLAY}, email {EMAIL}, or use the contact page. The previous site also mentioned an online contact form. This new site opens your email app instead of storing the message."),
    ]
    blocks = "\n".join(
        f"<details class=\"card\"><summary><h3>{html.escape(q)}</h3></summary><p>{html.escape(a)}</p></details>"
        for q, a in items
    )
    body = f"""
    <section class="page-hero"><div class="wrap">
      {crumbs(directory, "FAQs")}
      <h1>Frequently asked questions</h1>
      <p class="lede">Answers published by American Hearts &amp; Home about services, Medicaid waiver programs, private pay, and getting started.</p>
      <div class="cards" style="grid-template-columns:1fr">{blocks}</div>
      <div class="note" style="margin-top:1rem"><strong>Employee app help.</strong> Questions about the CareSmartz360 caregiver app are answered in <a href="https://www.intercom.help/caresmartz/en/collections/959306-mobile-app">CareSmartz’s mobile app help</a>. HeartsHQ, the agency’s own work app, has a <a href="{rel(directory, "app-privacy/")}">privacy policy</a> and a <a href="{rel(directory, "delete-account/")}">delete-account page</a>.</div>
    </div></section>
    {cta(directory, "Still have questions?")}
    """
    desc = "Frequently asked questions about American Hearts & Home services, Medicaid programs, caregiver screening, and how to start care."
    write(directory, layout("FAQs | American Hearts & Home", desc, directory, "faqs", body))


def testimonials():
    directory = "testimonials/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Testimonials")}
      <h1>Testimonials</h1>
      <div class="note"><strong>The previous testimonials page is not republished.</strong> It was unfinished placeholder text, sample names, and a pricing section with no prices. Those are not real reviews, so they are not shown here.</div>
      <h2>Quote published on the homepage</h2>
      <blockquote class="quote">
        <p>“American Hearts &amp; Home has been a blessing for our family. The caregiver is dependable, professional, and truly cares. We finally have peace of mind knowing our loved one is in good hands.”</p>
        <cite>— The Johnson Family</cite>
      </blockquote>
      <p>No other client reviews were published as finished content.</p>
    </div></section>
    """
    desc = "The only finished client quote published by American Hearts & Home is from the Johnson Family. Placeholder testimonials were removed."
    write(directory, layout("Testimonials | American Hearts & Home", desc, directory, "", body))


def careers_body(directory):
    return f"""
    <section class="page-hero"><div class="wrap">
      {crumbs(directory, "Careers")}
      <p class="kicker">Now hiring · GA · TN · SC</p>
      <h1>Careers</h1>
      <p class="lede">Join American Hearts &amp; Home, a CHAP-accredited agency providing non-medical home care, private duty nursing, and pediatric GAPP support. Flexible schedules. Supportive leadership. Meaningful work every day.</p>
      <div class="actions">
        <a class="btn btn-primary" href="https://aheartsh.caresmartz360.com/v2/caregiver-applicant-form">Apply on CareSmartz360</a>
        <a class="btn btn-ghost" href="#open-roles">View open roles</a>
      </div>
      <ul class="checks">
        <li>Full-time, part-time, and PRN</li>
        <li>Weekly direct deposit</li>
        <li>Work close to home</li>
      </ul>
    </div></section>
    <section class="section" id="open-shifts"><div class="wrap">
      <h2>Open shifts</h2>
      <p>These in-home caregiver shifts were listed on the careers page. Call {PHONE_DISPLAY} to confirm a shift is still open.</p>
      <table>
        <thead><tr><th>Role</th><th>Where</th><th>Schedule</th><th>Pay</th><th>Notes</th></tr></thead>
        <tbody>
          <tr><td>Caregiver</td><td>Newnan, GA</td><td>Mon–Thu 2:00–4:30 PM, Fri 2:00–5:00 PM</td><td>$15/hr · Part-time</td><td>Companionship, daily activities, and light housekeeping. Home care agency experience and reliable transportation required.</td></tr>
          <tr><td>Caregiver</td><td>Ellijay, GA</td><td>Mon–Thu 9:00 AM–12:00 PM</td><td>$15/hr · Part-time</td><td>Companionship, daily activities, and light housekeeping. Home care agency experience and reliable transportation required.</td></tr>
        </tbody>
      </table>
    </div></section>
    <section class="section section-cream" id="open-roles"><div class="wrap">
      <h2>Open roles</h2>
      <p>Hiring covers caregiving, nursing, and office roles. If you do not see a fit, send a general application. The agency reviews applicants as cases open.</p>
      <div class="cards">
        <article class="card"><h3>Caregiver / Companion</h3><p>Companionship, supervision, meal prep, light housekeeping, and daily living support. Locations: GA, TN, SC. Full-time, part-time, or PRN.</p><a href="{rel(directory, "apply-caregiver-companion/")}">Apply for this role</a></article>
        <article class="card"><h3>CNA</h3><p>Hands-on personal care including bathing, dressing, mobility, and ADL support under the care plan. Locations: GA, TN, SC. Certification required.</p><a href="{rel(directory, "apply-cna-certified-nursing-assistant/")}">Apply for this role</a></article>
        <article class="card"><h3>PCA</h3><p>Personal care and daily living activities. Training is available for qualified candidates depending on the role. Locations: GA, TN, SC.</p><a href="{rel(directory, "apply-pca-personal-care-assistant/")}">Apply for this role</a></article>
        <article class="card"><h3>LPN / RN</h3><p>Skilled nursing in the home: assessments, medication management, chronic disease monitoring, wound care, and pediatric GAPP support. Active license required. Locations: GA, TN, SC.</p><a href="{rel(directory, "apply-lpn-rn-private-duty-pediatric/")}">Apply for this role</a></article>
        <article class="card"><h3>Office / administrative staff</h3><p>Scheduling, intake, caregiver coordination, HR, recruiting, or front office. Office locations vary. Full-time or part-time.</p><a href="{rel(directory, "apply-office-administrative-staff/")}">Apply for this role</a></article>
      </div>
    </div></section>
    <section class="section"><div class="wrap prose">
      <h2>How to apply</h2>
      <p>The careers page says most applicants complete hiring within about 5–10 business days, depending on background screening and credential verification.</p>
      <ol class="list">
        <li>Send an application. Email <a href="mailto:{EMAIL}">{EMAIL}</a> with the role, résumé if available, preferred locations, and availability, or use CareSmartz360.</li>
        <li>The team reviews the information and reaches out about fit, schedule, and next steps.</li>
        <li>Applicants complete a background screening and employment eligibility. Bring required IDs and any licenses or certifications.</li>
        <li>Complete orientation and training, then begin matching with clients. Schedules are available in the CareSmartz360 Caregiver App.</li>
      </ol>
      <h2>What the agency offers</h2>
      <ul class="list">
        <li>Flexible scheduling — full-time, part-time, and PRN</li>
        <li>Weekly direct deposit</li>
        <li>Cases matched close to home when possible</li>
        <li>Supportive coordinators and leadership</li>
        <li>Training and onboarding</li>
        <li>Ongoing training</li>
        <li>Work with seniors, adults with disabilities, and pediatric clients</li>
      </ul>
      <p>American Hearts &amp; Home is an Equal Opportunity Employer. It considers all qualified applicants without regard to race, color, religion, sex, national origin, age, disability, veteran status, or any other protected characteristic.</p>
      <p>Prefer email? <a href="mailto:{EMAIL}?subject=Careers%20application%20-%20American%20Hearts%20%26%20Home">{EMAIL}</a> · Or call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
    </div></section>
    """


def careers():
    desc = "American Hearts & Home is hiring caregivers, CNAs, PCAs, nurses, and office staff in Georgia, Tennessee, and South Carolina. Apply by email or CareSmartz360."
    title = "Careers | American Hearts & Home"
    for directory, canonical in (("careers/", "careers/"), ("team/", "careers/")):
        write(directory, layout(title, desc, directory, "careers", careers_body(directory), canonical_path=canonical))


def apply_page(directory, title, intro):
    form = mailto_form(
        f"Application — {title}",
        APPLY_FIELDS,
        f"This button opens your email app to {EMAIL}. It does not store your application. For the agency’s full online application, use CareSmartz360.",
    )
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, title)}
      <p class="crumbs"><a href="{rel(directory, "careers/")}">Careers</a> / {html.escape(title)}</p>
      <h1>{html.escape(title)}</h1>
      <p>{intro}</p>
      <p><a class="btn btn-primary" href="https://aheartsh.caresmartz360.com/v2/caregiver-applicant-form">Apply on CareSmartz360</a></p>
      <h2>Or email this role</h2>
      {form}
      <p>American Hearts &amp; Home is an Equal Opportunity Employer. <a href="{rel(directory, "careers/")}">Back to open roles</a>.</p>
      <p>After you apply, the previous confirmation page invites you to <a href="{rel(directory, "application-received/")}">schedule a 15-minute phone interview</a>.</p>
    </div></section>
    """
    desc = f"Apply for {title} at American Hearts & Home. Use CareSmartz360 or email {EMAIL}. Applications are not stored on this website."
    write(directory, layout(f"{title} | American Hearts & Home Careers", desc, directory, "careers", body))


def apply_pages():
    apply_page(
        "apply-caregiver-companion/",
        "Apply — Caregiver / Companion",
        "Join American Hearts &amp; Home as a Caregiver / Companion. The agency describes this role as compassionate, dependable support so clients can live safely and comfortably at home.",
    )
    apply_page(
        "apply-cna-certified-nursing-assistant/",
        "Apply — CNA",
        "Join the clinical team as a Certified Nursing Assistant. The agency describes CNAs as skilled, compassionate caregivers who deliver dependable in-home support.",
    )
    apply_page(
        "apply-pca-personal-care-assistant/",
        "Apply — PCA",
        "Join as a Personal Care Assistant. The agency describes PCAs as dependable, compassionate team members who support clients with dignity and independence at home.",
    )
    apply_page(
        "apply-lpn-rn-private-duty-pediatric/",
        "Apply — LPN / RN, private duty and pediatric",
        "LPNs and RNs support private-duty and pediatric clients. The agency describes the role as skilled, compassionate clinical care and close partnership with families.",
    )
    apply_page(
        "apply-office-administrative-staff/",
        "Apply — Office / administrative staff",
        "Office and administrative roles help the care team serve families, including scheduling, intake, HR, recruiting, and front-office support.",
    )


def application_received():
    directory = "application-received/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Application received")}
      <h1>Thank you for applying</h1>
      <p>Pick a time for your 15-minute phone interview. At your scheduled time, please call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
      <p><a class="btn btn-primary" href="https://outlook.office.com/book/ScheduleYourPhoneInterviewHomeCarePosition@aheartsh.com/">Schedule my phone interview</a></p>
      <p class="form-help">That scheduling link was published on the agency’s application-received page. This website does not record whether an application was submitted. If you have not applied yet, start on <a href="{rel(directory, "careers/")}">Careers</a>.</p>
    </div></section>
    """
    desc = "After applying to American Hearts & Home, schedule a 15-minute phone interview and call 470-305-1490 at the scheduled time."
    write(directory, layout("Application received | American Hearts & Home", desc, directory, "careers", body))


def contact():
    directory = "contact-us/"
    form = mailto_form(
        "Care request — American Hearts & Home",
        CONTACT_FIELDS,
        f"Sending a message opens your own email app, addressed to {EMAIL}. This website does not store or forward the form. If email is inconvenient, call {PHONE_DISPLAY}.",
    )
    body = f"""
    <section class="page-hero"><div class="wrap">
      {crumbs(directory, "Contact")}
      <h1>Contact us</h1>
      <p class="lede">Contact us for a free consultation.</p>
      <div class="split">
        <div>
          <h2>General contact information</h2>
          <dl class="hours">
            <dt>Phone</dt><dd><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></dd>
            <dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
            <dt>Fax</dt><dd>{FAX}</dd>
            <dt>Mail</dt><dd>{MAIL}</dd>
          </dl>
          {NOTE_HOURS}
          <p>Services are described as available 24 hours a day, 7 days a week, including weekends and holidays. The office brings care to the home.</p>
          <div class="note"><strong>Social links.</strong> The previous footer showed icons labeled Facebook, LinkedIn, Pinterest, Dribbble, and WhatsApp, but no working profile addresses were published. Those icons are not repeated. Add real profile links here when the agency provides them.</div>
        </div>
        <div id="request">
          <h2>Leave a message</h2>
          <p>The agency invites questions about care, employment, or partnership information.</p>
          {form}
        </div>
      </div>
    </div></section>
    """
    # json-ld only on contact? homepage has it separately
    desc = "Contact American Hearts & Home at 470-305-1490 or office@aheartsh.com. Office in Hiram, Georgia. Free consultation."
    write(directory, layout("Contact Us | American Hearts & Home", desc, directory, "contact", body))


PRIVACY = r"""
<p><strong>Effective date: October 17, 2026</strong></p>
<p>This policy explains how American Hearts &amp; Home LLC (A Heart SH) (“we,” “us,” “our”) collects, uses, shares, and protects information in the HeartsHQ mobile app (the “App”). We are a home care agency based in Georgia.</p>
<h2>Who the App is for</h2>
<p>HeartsHQ is a work app for our caregivers and employees. It is not a consumer app, and it is not meant for anyone under 18.</p>
<h2>The short version</h2>
<ul class="list">
  <li>We collect your location only when you clock in, clock out, and (optionally) save a visit signature. Never in the background, and never continuously.</li>
  <li>The App has no advertising, no analytics, and no third-party tracking tools.</li>
  <li>We do not sell your information.</li>
  <li>Sensitive tax, employment, and bank information is encrypted.</li>
  <li>Your data is hosted on Microsoft Azure in the United States.</li>
</ul>
<h2>Information we collect</h2>
<h3>Account information</h3>
<p>Your name, your work email, and the password you create when you activate your account.</p>
<h3>Location (clock-in, clock-out, and visit signatures)</h3>
<p>The App takes one location reading when you clock in to a visit and one when you clock out. It may also take one optional reading when a visit signature is saved. The App never tracks your location in the background or continuously.</p>
<p>We use these readings for Electronic Visit Verification (EVV), which confirms that a visit happened at the right place and time. We do not use your location for marketing, and we never sell it.</p>
<h3>Visit records</h3>
<p>Shift times, completed tasks, visit notes, and incident reports. These records may contain client health information, which we protect as HIPAA requires.</p>
<h3>Signatures</h3>
<p>Signatures you or a client draw in the App, for example to confirm a visit or sign a form.</p>
<h3>Documents and photos you upload</h3>
<p>You can upload documents by choosing them from your phone’s files or photo library. The App only sees the files and photos you pick. The App does not use your camera.</p>
<h3>Tax and employment forms</h3>
<p>The App collects information for your W-4 (federal tax withholding), G-4 (Georgia tax withholding), and I-9 (employment eligibility) forms.</p>
<p>For your Social Security number, the App collects only the last 4 digits. If your full number must be verified (for example, for I-9 Section 2 or E-Verify), our office does that outside the App.</p>
<p>Other sensitive information on these forms is encrypted.</p>
<h3>Direct deposit</h3>
<p>The bank details you provide for direct deposit, such as your account and routing numbers. This information is encrypted.</p>
<h3>Messages</h3>
<p>Your in-app messages with our office, and agency announcements.</p>
<h3>Device and technical information</h3>
<p>Install ID and app version: the App sends a random ID created when the App was installed, plus the App’s version number. This helps us tell devices apart and support you. It is not an advertising ID.</p>
<p>IP address: like any online service, our server sees your device’s IP address when the App connects to it.</p>
<p>We do not collect your advertising ID.</p>
<h3>Push notifications</h3>
<p>If you allow notifications, the App receives a push notification token so we can send you alerts. Notifications are delivered through Expo’s push service and Google’s messaging services. Notifications do not contain client details.</p>
<h2>No ads, no analytics, no tracking</h2>
<p>The App does not include advertising, analytics, or third-party tracking software (SDKs). We do not use your information for advertising.</p>
<h2>How we use information</h2>
<p>We use this information to:</p>
<ul class="list">
  <li>verify visits (EVV);</li>
  <li>keep accurate care and billing records;</li>
  <li>run payroll, including tax withholding and direct deposit;</li>
  <li>complete required employment forms;</li>
  <li>onboard and support our caregivers and employees; and</li>
  <li>communicate with you.</li>
</ul>
<h2>How we share information</h2>
<p>We do not sell your information. We share it only:</p>
<ul class="list">
  <li>with service providers that host or process it for us, including the push notification services described above;</li>
  <li>with state Medicaid programs and their EVV vendors, who receive EVV visit data (visit time, location, and service provided);</li>
  <li>with payroll and tax agencies; and</li>
  <li>when required by law.</li>
</ul>
<h2>Where your data is stored</h2>
<p>HeartsHQ is hosted on Microsoft Azure, in data centers in the United States, under a Business Associate Agreement with Microsoft.</p>
<h2>How we protect information</h2>
<p>We use reasonable safeguards to protect your information. Sensitive tax, employment, and direct deposit information is encrypted. Access is limited to people who need it to do their jobs. No system is perfectly secure, but we work to protect your information.</p>
<h2>How long we keep information</h2>
<p>We keep information only as long as we need it to run the App and our services, or as long as the law requires.</p>
<h2>Delete your data</h2>
<p>You can delete your HeartsHQ account and related data in any of these ways:</p>
<ul class="list">
  <li>In the App, go to Settings &gt; Delete my account.</li>
  <li>Email office@aheartsh.com from the work email linked to your account, with the subject line “HeartsHQ account deletion request.”</li>
</ul>
<p>We will confirm the request comes from you and complete it within 30 days.</p>
<p>Some records must be kept by law even after your account is deleted. These include payroll records, tax records, I-9 forms, and EVV visit records. We keep these records for the period the law requires, and then delete them.</p>
<p>See also the <a href="../delete-account/">delete-account page</a>, which includes deleting the account in the app under Account, then Delete account, and by phone.</p>
<h2>Children</h2>
<p>The App is for our employees and is not meant for anyone under 18. We do not knowingly collect information from children. If you believe a child has given us information through the App, contact us and we will delete it.</p>
<h2>Changes to this policy</h2>
<p>If we update this policy, we will post the new version on this page and change the effective date above.</p>
<h2>Contact us</h2>
<p>American Hearts &amp; Home LLC (A Heart SH)<br>
Email: <a href="mailto:office@aheartsh.com">office@aheartsh.com</a><br>
Phone: <a href="tel:+14703051490">470-305-1490</a><br>
Mail: P.O. Box 1821, Hiram, GA 30141</p>
"""


def privacy():
    directory = "app-privacy/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "HeartsHQ Privacy Policy")}
      <h1>HeartsHQ Privacy Policy</h1>
      {PRIVACY}
    </div></section>
    """
    desc = "HeartsHQ privacy policy for American Hearts & Home LLC. The caregiver app collects location only at clock-in, clock-out, and optional visit signatures."
    write(directory, layout("HeartsHQ Privacy Policy | American Hearts & Home", desc, directory, "", body))


def delete_account():
    directory = "delete-account/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Delete account")}
      <h1>Delete your HeartsHQ account</h1>
      <p>HeartsHQ is a work app for caregivers and employees of American Hearts &amp; Home LLC (A Heart SH). It is not a consumer app, and it is not meant for anyone under 18.</p>
      <p>App users can delete their account in any of these ways:</p>
      <ol class="list">
        <li>In the app, open <strong>Account</strong>, then <strong>Delete account</strong>.</li>
        <li>Call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</li>
        <li>Email <a href="mailto:{EMAIL}?subject=HeartsHQ%20account%20deletion%20request">{EMAIL}</a>.</li>
      </ol>
      <p>The published <a href="{rel(directory, "app-privacy/")}">HeartsHQ Privacy Policy</a> also says you can delete the account in the app under <strong>Settings &gt; Delete my account</strong>, and asks you to email from the work email linked to the account with the subject line “HeartsHQ account deletion request.” If you do not see Account, then Delete account, use Settings &gt; Delete my account, or call or email.</p>
      <p>The privacy policy says the agency will confirm the request comes from you and complete it within 30 days.</p>
      <p>Some records must be kept by law even after the account is deleted. These include payroll records, tax records, I-9 forms, and EVV visit records. Those records are kept for the period the law requires, and then deleted.</p>
      <div class="note"><strong>This page does not delete an account by itself.</strong> Use the app, the phone number, or email. There is no button here that erases data in the background.</div>
      <p>American Hearts &amp; Home LLC (A Heart SH)<br>
      Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br>
      Phone: <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><br>
      Mail: {MAIL}</p>
    </div></section>
    """
    desc = "Delete a HeartsHQ account in the app under Account, then Delete account, or call 470-305-1490 or email office@aheartsh.com."
    write(directory, layout("Delete your HeartsHQ account | American Hearts & Home", desc, directory, "", body))


def legal():
    directory = "legal/"
    body = f"""
    <section class="page-hero"><div class="wrap prose">
      {crumbs(directory, "Legal notice")}
      <h1>Website legal notice</h1>
      <div class="note"><strong>Placeholder.</strong> The previous website footer linked to Disclaimer, Privacy Policy, and Terms &amp; Conditions, but those links did not open a published policy. No general website privacy policy or terms were recovered, so none are invented here.</div>
      <p>The HeartsHQ app privacy policy is published: <a href="{rel(directory, "app-privacy/")}">HeartsHQ Privacy Policy</a>.</p>
      <p>Account deletion for the app is explained on <a href="{rel(directory, "delete-account/")}">Delete your HeartsHQ account</a>.</p>
      <p>Medicaid application help includes this agency disclaimer: American Hearts &amp; Home provides application guidance and support. It does not determine Medicaid eligibility and cannot guarantee approval. Eligibility decisions are made by the State of Georgia and applicable Medicaid agencies.</p>
    </div></section>
    """
    desc = "The previous American Hearts & Home site did not publish a general privacy policy or terms. The HeartsHQ app privacy policy is available."
    write(directory, layout("Legal notice | American Hearts & Home", desc, directory, "", body))


def not_found():
    body = """
    <section class="page-hero"><div class="wrap prose">
      <h1>Page not found</h1>
      <p>That page is not on this site. Try the <a href="index.html">homepage</a>, <a href="services/">services</a>, or <a href="contact-us/">contact</a>.</p>
    </div></section>
    """
    # 404 is served from the site root on most hosts; use root-relative asset paths via directory ""
    write("", layout("Page not found | American Hearts & Home", "That page is not on the American Hearts & Home website.", "", "", body), filename="404.html")


def homepage_jsonld():
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    data = """
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "LocalBusiness",
      "name": "American Hearts & Home LLC",
      "alternateName": "A Heart SH",
      "url": "https://aheartsandhome.com/",
      "telephone": "+1-470-305-1490",
      "email": "office@aheartsh.com",
      "faxNumber": "+1-770-629-4749",
      "image": "https://aheartsandhome.com/assets/img/logo.png",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "P.O. Box 1821",
        "addressLocality": "Hiram",
        "addressRegion": "GA",
        "postalCode": "30141",
        "addressCountry": "US"
      },
      "areaServed": ["Georgia", "Tennessee", "South Carolina"]
    }
    </script>
    """
    text = text.replace("</head>", data + "\n</head>", 1)
    path.write_text(text, encoding="utf-8")


def sitemap_and_robots():
    pages = []
    for path in ROOT.rglob("index.html"):
        rel_path = path.parent.relative_to(ROOT).as_posix()
        url = SITE + "/" if rel_path == "." else f"{SITE}/{rel_path}/"
        pages.append(url)
    urls = "\n".join(f"  <url><loc>{html.escape(u)}</loc></url>" for u in sorted(pages))
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls
        + "\n</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n",
        encoding="utf-8",
    )


def check_links():
    missing = []
    hrefs = re.compile(r'href="([^"]+)"')
    for path in list(ROOT.rglob("*.html")):
        text = path.read_text(encoding="utf-8")
        base = path.parent
        for href in hrefs.findall(text):
            if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            target = href.split("#", 1)[0]
            if not target or target == "/":
                continue
            if target.startswith("/"):
                dest = ROOT / target.lstrip("/")
            else:
                dest = (base / target).resolve()
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.exists():
                missing.append(f"{path.relative_to(ROOT)} -> {href}")
    if missing:
        raise SystemExit("Missing links:\n" + "\n".join(missing))
    print(f"Link check ok ({len(list(ROOT.rglob('index.html')))} pages)")


def main():
    home()
    about()
    services()
    personal_care()
    nursing()
    companion()
    gapp()
    idd()
    telehealth()
    waiver()
    medicaid_help()
    family()
    areas()
    accreditation()
    faqs()
    testimonials()
    careers()
    apply_pages()
    application_received()
    contact()
    privacy()
    delete_account()
    legal()
    not_found()
    homepage_jsonld()
    sitemap_and_robots()
    check_links()


if __name__ == "__main__":
    main()
