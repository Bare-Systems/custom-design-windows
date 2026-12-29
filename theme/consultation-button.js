function ConsultationButton({ jsxRuntime: { jsx }, Link, to }) {
    return jsx(Link, {
        to,
        className: "consultation-button",
        children: "Free 1-hour consultation",
    });
}
