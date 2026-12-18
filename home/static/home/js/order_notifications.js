
/* =========================================
   RASHMIKA ENTERPRISES - NOTIFICATIONS
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {

    const area = document.querySelector("[data-order-notifications]");

    if (!area) return;

    const toggleButton = area.querySelector("[data-notification-toggle]");
    const panel = area.querySelector("[data-notification-panel]");
    const countBadge = area.querySelector("[data-notification-count]");
    const notificationList = area.querySelector("[data-notification-list]");
    const markAllButton = area.querySelector("[data-mark-all-read]");

    if (!toggleButton || !panel || !countBadge || !notificationList) {
        console.error("Notification HTML elements missing.");
        return;
    }

    const endpoint = window.KITCHENCRAFT_NOTIFICATIONS_URL;
    const markReadEndpoint = window.KITCHENCRAFT_MARK_READ_URL;

    let notifications = [];
    let unreadCount = 0;

    // Get CSRF token
    function getCookie(name) {
        let cookieValue = null;

        if (document.cookie) {
            document.cookie.split(";").forEach(function (cookie) {
                cookie = cookie.trim();

                if (cookie.startsWith(name + "=")) {
                    cookieValue = decodeURIComponent(
                        cookie.substring(name.length + 1)
                    );
                }
            });
        }

        return cookieValue;
    }

    // Update unread count
    function updateCount() {
        countBadge.textContent = unreadCount;
        countBadge.hidden = unreadCount <= 0;
    }

    // Display notifications
    function renderNotifications() {

        notificationList.replaceChildren();

        if (notifications.length === 0) {
            const empty = document.createElement("p");
            empty.textContent = "No notifications yet.";
            notificationList.appendChild(empty);
            return;
        }

        notifications.forEach(function (item) {

            const card = document.createElement("div");
            card.className = "notification-item";

            if (!item.is_read) {
                card.classList.add("unread");
            }

            const title = document.createElement("strong");
            title.textContent = item.title || "Order Update";

            const message = document.createElement("p");
            message.textContent = item.message || "";

            const time = document.createElement("small");
            time.textContent = item.created_at || "";

            card.appendChild(title);
            card.appendChild(message);
            card.appendChild(time);

            notificationList.appendChild(card);
        });
    }

    // Load notifications from Django
    async function refreshNotifications() {

        if (!endpoint) {
            console.warn("Notification API URL is missing.");
            return;
        }

        try {
            const response = await fetch(endpoint, {
                method: "GET",
                headers: {
                    "Accept": "application/json"
                },
                credentials: "same-origin"
            });

            if (!response.ok) {
                throw new Error("Notification API error: " + response.status);
            }

            const data = await response.json();

            notifications = Array.isArray(data.notifications)
                ? data.notifications
                : [];

            unreadCount = Number(data.unread_count) || 0;

            updateCount();
            renderNotifications();

        } catch (error) {
            console.error("Notification loading failed:", error);
        }
    }

    // Open / close panel
    toggleButton.addEventListener("click", function (event) {

        event.stopPropagation();

        panel.hidden = !panel.hidden;

        toggleButton.setAttribute(
            "aria-expanded",
            String(!panel.hidden)
        );

        if (!panel.hidden) {
            refreshNotifications();
        }
    });

    // Close panel outside click
    document.addEventListener("click", function (event) {

        if (!area.contains(event.target)) {
            panel.hidden = true;
            toggleButton.setAttribute("aria-expanded", "false");
        }
    });

    // Close using Escape
    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            panel.hidden = true;
            toggleButton.setAttribute("aria-expanded", "false");
        }
    });

    // Mark all as read in database
    if (markAllButton) {

        markAllButton.addEventListener("click", async function () {

            if (!markReadEndpoint) {
                console.error("Mark-read URL is missing.");
                return;
            }

            markAllButton.disabled = true;

            try {
                const response = await fetch(markReadEndpoint, {
                    method: "POST",
                    credentials: "same-origin",
                    headers: {
                        "X-CSRFToken": getCookie("csrftoken"),
                        "X-Requested-With": "XMLHttpRequest"
                    }
                });

                if (!response.ok) {
                    throw new Error("Unable to mark notifications as read.");
                }

                notifications = notifications.map(function (item) {
                    return { ...item, is_read: true };
                });

                unreadCount = 0;

                updateCount();
                renderNotifications();

            } catch (error) {
                console.error("Mark-read error:", error);
                alert("Unable to update notifications. Please try again.");
            } finally {
                markAllButton.disabled = false;
            }
        });
    }

    // Initial load
    refreshNotifications();

    // Auto refresh every 30 seconds
    window.setInterval(refreshNotifications, 30000);

});
