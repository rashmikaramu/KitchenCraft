
document.addEventListener("DOMContentLoaded", function () {

    const notificationURL =
        "/admin/home/order/order-notifications/";

    function showNotifications(orders) {

        if (!orders || orders.length === 0) {
            return;
        }

        const popup = document.createElement("div");

        popup.style.cssText = `
            position: fixed;
            top: 25px;
            right: 25px;
            width: 340px;
            max-width: calc(100vw - 40px);
            background: white;
            color: #222;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 5px 25px rgba(0,0,0,0.25);
            z-index: 99999;
            font-family: Arial, sans-serif;
        `;

        const heading = document.createElement("h3");
        heading.textContent =
            "🔔 New Orders (" + orders.length + ")";

        popup.appendChild(heading);

        orders.forEach(function (order) {

            const card = document.createElement("div");

            card.style.cssText = `
                border-top: 1px solid #ddd;
                padding: 12px 0;
            `;

            const customer = document.createElement("p");
            customer.textContent =
                "Customer: " + order.customer_name;

            const orderId = document.createElement("p");
            orderId.textContent =
                "Order ID: #" + order.id;

            const status = document.createElement("p");
            status.textContent =
                "Status: " + order.status;

            const amount = document.createElement("p");
            amount.textContent =
                "Total: ₹" + order.total_amount;

            const link = document.createElement("a");
            link.href = order.url;
            link.textContent = "View Details";

            link.style.cssText = `
                display: inline-block;
                background: #47765b;
                color: white;
                padding: 8px 14px;
                border-radius: 6px;
                text-decoration: none;
            `;

            card.appendChild(orderId);
            card.appendChild(customer);
            card.appendChild(status);
            card.appendChild(amount);
            card.appendChild(link);

            popup.appendChild(card);
        });

        const closeButton = document.createElement("button");
        closeButton.textContent = "Close";

        closeButton.style.cssText = `
            margin-top: 10px;
            padding: 8px 15px;
            cursor: pointer;
        `;

        closeButton.addEventListener("click", function () {
            popup.remove();
        });

        popup.appendChild(closeButton);

        document.body.appendChild(popup);
    }

    function checkNewOrders() {

        fetch(notificationURL, {
            method: "GET",
            credentials: "same-origin"
        })
        .then(response => {
            if (!response.ok) {
                throw new Error("Notification request failed");
            }
            return response.json();
        })
        .then(data => {
            showNotifications(data.notifications);
        })
        .catch(error => {
            console.error("Order notification error:", error);
        });
    }

    // Check immediately
    checkNewOrders();

    // Check every 10 seconds
    setInterval(checkNewOrders, 10000);

});
