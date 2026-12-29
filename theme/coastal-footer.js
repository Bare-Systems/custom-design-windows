function CoastalFooter({ jsxRuntime: { jsx, jsxs }, Link, base, image, icons }) {
    const pages = [
        ["Home", ""],
        ["About", "about"],
        ["Window treatments", "window-treatments"],
        ["Gallery", "gallery"],
        ["Solar screen shades", "solar-screen-shades"],
        ["Reviews", "reviews"],
        ["FAQ", "custom-window-treatments-faq-fort-lauderdale-"],
        ["Contact", "contact"],
    ];
    const profiles = [
        ["Facebook", "Custom Design Windows on Facebook", "https://www.facebook.com/customdesignwindows/", icons[0]],
        ["Instagram", "Custom Design Windows on Instagram", "https://www.instagram.com/customdesignwindows", icons[1]],
        ["LinkedIn", "Dale Iarossi on LinkedIn", "https://www.linkedin.com/in/dale-iarossi-1387bb2b/", icons[2]],
    ];

    return jsxs("footer", { className: "coastal-footer", children: [
        jsxs("div", { className: "coastal-footer-inner coastal-footer-intro", children: [
            jsxs("div", { className: "coastal-footer-copy", children: [
                jsx("p", { className: "coastal-footer-location", children: "Fort Lauderdale, Florida" }),
                jsx("h2", { children: "Let’s talk about your windows." }),
                jsx("p", { className: "coastal-footer-description",
                    children: "Find the right balance of light, privacy, and a view." }),
                jsxs(Link, { to: base + "contact", className: "coastal-footer-cta", children: [
                    "Request a free in-home consultation",
                    jsx("span", { "aria-hidden": true, children: "→" }),
                ] }),
            ] }),
            jsx("div", { className: "coastal-footer-window", children: jsx("img", {
                src: image, width: 1200, height: 667, alt: "", loading: "lazy", decoding: "async",
            }) }),
        ] }),
        jsxs("div", { className: "coastal-footer-inner coastal-footer-details", children: [
            jsxs("div", { className: "coastal-footer-brand", children: [
                jsx(Link, { to: base, children: "Custom Design Windows" }),
                jsx("p", { children: "Over 40 years serving Broward County." }),
            ] }),
            jsxs("nav", { "aria-labelledby": "footer-explore", children: [
                jsx("h3", { id: "footer-explore", className: "coastal-footer-label", children: "Explore" }),
                jsx("ul", { className: "coastal-footer-pages", children: pages.map(([label, path]) =>
                    jsx("li", { children: jsx(Link, { to: base + path, children: label }) }, path)
                ) }),
            ] }),
            jsxs("div", { children: [
                jsx("h3", { className: "coastal-footer-label", children: "Get in touch" }),
                jsxs("ul", { className: "coastal-footer-contact", children: [
                    jsx("li", { children: jsx("a", { href: "tel:954-654-0821", children: "(954) 654-0821" }) }),
                    jsx("li", { children: jsx("a", { href: "mailto:customdesignwindows1@gmail.com",
                        children: "customdesignwindows1@gmail.com" }) }),
                    jsx("li", { children: "By appointment only" }),
                ] }),
            ] }),
            jsxs("div", { children: [
                jsx("h3", { className: "coastal-footer-label", children: "Follow" }),
                jsx("ul", { className: "coastal-footer-social", children: profiles.map(([label, name, url, Icon]) =>
                    jsx("li", { children: jsxs("a", { href: url, target: "_blank", rel: "noopener noreferrer",
                        "aria-label": name, children: [jsx(Icon, { size: 16, "aria-hidden": true }), label] }) }, label)
                ) }),
            ] }),
        ] }),
        jsxs("div", { className: "coastal-footer-inner coastal-footer-credits", children: [
            jsxs("p", { children: ["© ", new Date().getFullYear(), " Custom Design Windows"] }),
            jsx("p", { children: "Major credit cards accepted" }),
            jsx("a", { href: "https://github.com/Bare-Systems", target: "_blank", rel: "noopener noreferrer",
                children: "Made by BareSystems" }),
        ] }),
    ] });
}
