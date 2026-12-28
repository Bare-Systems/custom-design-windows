// The mirror build adds this component to the captured React bundle.
function ProjectGallery({ react, jsxRuntime, photos, resetScroll }) {
    const { useLayoutEffect, useRef, useState } = react;
    const { jsx, jsxs } = jsxRuntime;
    const gallery = useRef(null);
    const stage = useRef(null);
    const [activeIndex, setActiveIndex] = useState(0);
    const lastIndex = photos.length - 1;

    useLayoutEffect(() => {
        let frame = 0;

        function updatePhoto() {
            frame = 0;
            const bounds = gallery.current.getBoundingClientRect();
            const travel = Math.max(1, bounds.height - stage.current.offsetHeight);
            const progress = Math.min(1, Math.max(0, -bounds.top / travel));
            setActiveIndex(Math.round(progress * lastIndex));
        }

        function scheduleUpdate() {
            if (!frame) frame = window.requestAnimationFrame(updatePhoto);
        }

        // Start a new navigation at the first photo. Let the browser restore back/forward scroll.
        if (resetScroll) window.scrollTo({ top: 0, behavior: "instant" });
        updatePhoto();
        window.addEventListener("scroll", scheduleUpdate, { passive: true });
        window.addEventListener("resize", scheduleUpdate);
        return () => {
            window.removeEventListener("scroll", scheduleUpdate);
            window.removeEventListener("resize", scheduleUpdate);
            window.cancelAnimationFrame(frame);
        };
    }, [lastIndex, resetScroll]);

    function goToPhoto(index) {
        if (index < 0 || index > lastIndex) return;
        const bounds = gallery.current.getBoundingClientRect();
        const travel = bounds.height - stage.current.offsetHeight;
        const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        window.scrollTo({
            top: window.scrollY + bounds.top + (travel * index) / lastIndex,
            behavior: reducedMotion ? "instant" : "smooth",
        });
    }

    return jsx("section", {
        ref: gallery,
        className: "project-gallery",
        "aria-labelledby": "project-gallery-title",
        style: { "--gallery-stops": lastIndex },
        children: jsxs("div", {
            ref: stage,
            className: "project-gallery-stage",
            children: [
                jsx("div", {
                    className: "project-gallery-photos",
                    children: photos.map((photo, index) => jsx("div", {
                        className: "project-gallery-slide",
                        "data-active": index === activeIndex ? "" : undefined,
                        "data-fill": photo.width >= 1000 && photo.width > photo.height ? "" : undefined,
                        "aria-hidden": index !== activeIndex,
                        style: {
                            "--project-photo": `url(${JSON.stringify(photo.src)})`,
                            "--project-photo-width": photo.width,
                        },
                        children: jsx("img", {
                            ...photo,
                            decoding: "async",
                            fetchpriority: index === 0 ? "high" : "low",
                        }),
                    }, photo.src)),
                }),
                jsxs("div", {
                    className: "project-gallery-title",
                    children: [
                        jsx("h1", { id: "project-gallery-title", children: "Project Gallery" }),
                        jsx("p", { children: "Scroll to explore" }),
                    ],
                }),
                jsxs("div", {
                    className: "project-gallery-toolbar",
                    children: [
                        jsx("span", {
                            className: "project-gallery-count",
                            "aria-hidden": true,
                            children: `${activeIndex + 1} / ${photos.length}`,
                        }),
                        jsx("span", {
                            className: "sr-only",
                            role: "status",
                            children: `Photo ${activeIndex + 1} of ${photos.length}. ${photos[activeIndex].alt}`,
                        }),
                        jsxs("div", {
                            className: "project-gallery-controls",
                            children: [
                                jsx("button", {
                                    type: "button",
                                    "aria-label": "Previous photo",
                                    "aria-disabled": activeIndex === 0,
                                    onClick: () => goToPhoto(activeIndex - 1),
                                    children: jsx("span", { "aria-hidden": true, children: "←" }),
                                }),
                                jsx("button", {
                                    type: "button",
                                    "aria-label": "Next photo",
                                    "aria-disabled": activeIndex === lastIndex,
                                    onClick: () => goToPhoto(activeIndex + 1),
                                    children: jsx("span", { "aria-hidden": true, children: "→" }),
                                }),
                            ],
                        }),
                    ],
                }),
            ],
        }),
    });
}
