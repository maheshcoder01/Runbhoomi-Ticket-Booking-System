// ============================================================================
// Runbhoomi Ticket Booking System - Frontend JavaScript (script.js)
// Handles:
//   1. Interactive Seat Selection & Live Total Price Calculation
//   2. Payment Simulation (UPI / Card Toggle & Fake Processing Delay)
//   3. Auto-hide Flash Alerts after 5 seconds
//   4. Instant client-side search filter on Home Page
// ============================================================================

document.addEventListener("DOMContentLoaded", function () {
    // ------------------------------------------------------------------------
    // 1. Auto-hide Flash Messages after 5 seconds
    // ------------------------------------------------------------------------
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach(function (alertBox) {
        setTimeout(function () {
            alertBox.style.transition = "opacity 0.5s ease";
            alertBox.style.opacity = "0";
            setTimeout(function () {
                alertBox.remove();
            }, 500);
        }, 5000);
    });

    // ------------------------------------------------------------------------
    // 2. Instant Search Filter on Home Page (works together with Flask search)
    // ------------------------------------------------------------------------
    const searchInput = document.getElementById("eventSearchInput");
    const eventCards = document.querySelectorAll(".event-card");

    if (searchInput && eventCards.length > 0) {
        searchInput.addEventListener("input", function () {
            const term = searchInput.value.trim().toLowerCase();
            eventCards.forEach(function (card) {
                const title = card.dataset.title || "";
                const category = card.dataset.category || "";
                const match = title.includes(term) || category.includes(term);
                card.style.display = match ? "flex" : "none";
            });
        });
    }

    // ------------------------------------------------------------------------
    // 3. Booking Page: Seat Selection & Payment Simulation
    // ------------------------------------------------------------------------
    const seatGrid = document.querySelector(".seat-grid");
    if (!seatGrid) {
        return; // Stop here if we are not on booking.html
    }

    const pricePerSeat = parseFloat(seatGrid.dataset.price) || 0;
    const seatButtons = seatGrid.querySelectorAll(".seat.available");
    const selectedSeatsInput = document.getElementById("selectedSeatsInput");
    const paymentMethodInput = document.getElementById("paymentMethodInput");

    const summarySeatsText = document.getElementById("summarySeatsText");
    const summarySeatCount = document.getElementById("summarySeatCount");
    const summaryTotalPrice = document.getElementById("summaryTotalPrice");
    const payBtnAmount = document.getElementById("payBtnAmount");

    const proceedToPaymentBtn = document.getElementById("proceedToPaymentBtn");
    const backToSeatsBtn = document.getElementById("backToSeatsBtn");
    const seatSelectionStep = document.getElementById("seatSelectionStep");
    const paymentStep = document.getElementById("paymentStep");
    const stepIndicator1 = document.getElementById("stepIndicator1");
    const stepIndicator2 = document.getElementById("stepIndicator2");

    const payTabs = document.querySelectorAll(".pay-tab");
    const upiFields = document.getElementById("upiFields");
    const cardFields = document.getElementById("cardFields");
    const bookingForm = document.getElementById("bookingForm");
    const confirmPayBtn = document.getElementById("confirmPayBtn");
    const paymentProcessing = document.getElementById("paymentProcessing");

    // Array to keep track of seats clicked by the user.
    let selectedSeats = [];

    // Update summary card and hidden form input whenever a seat is clicked.
    function updateBookingSummary() {
        const count = selectedSeats.length;
        const total = count * pricePerSeat;

        selectedSeatsInput.value = selectedSeats.join(", ");
        summarySeatsText.textContent = count > 0 ? selectedSeats.join(", ") : "None";
        summarySeatCount.textContent = count;
        summaryTotalPrice.textContent = total.toFixed(2);
        payBtnAmount.textContent = total.toFixed(0);

        proceedToPaymentBtn.disabled = count === 0;
    }

    // Add click listener to each available seat button.
    seatButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            const seatName = button.dataset.seat;

            if (selectedSeats.includes(seatName)) {
                // Deselect seat if already selected.
                selectedSeats = selectedSeats.filter(function (s) {
                    return s !== seatName;
                });
                button.classList.remove("selected");
            } else {
                // Limit to 10 seats per booking to keep it realistic.
                if (selectedSeats.length >= 10) {
                    alert("You can select a maximum of 10 seats per booking.");
                    return;
                }
                selectedSeats.push(seatName);
                button.classList.add("selected");
            }

            // Sort seat names nicely (A1, A2, B1...)
            selectedSeats.sort();
            updateBookingSummary();
        });
    });

    // Move from Step 1 (Select Seats) to Step 2 (Payment Simulation).
    proceedToPaymentBtn.addEventListener("click", function () {
        if (selectedSeats.length === 0) {
            alert("Please select at least one seat first.");
            return;
        }
        seatSelectionStep.classList.add("hidden");
        paymentStep.classList.remove("hidden");
        stepIndicator1.classList.remove("active");
        stepIndicator1.classList.add("done");
        stepIndicator2.classList.add("active");
        window.scrollTo({ top: 0, behavior: "smooth" });
    });

    // Move back from Step 2 to Step 1.
    backToSeatsBtn.addEventListener("click", function () {
        paymentStep.classList.add("hidden");
        seatSelectionStep.classList.remove("hidden");
        stepIndicator2.classList.remove("active");
        stepIndicator1.classList.remove("done");
        stepIndicator1.classList.add("active");
    });

    // Toggle between UPI and Card payment methods.
    payTabs.forEach(function (tab) {
        tab.addEventListener("click", function () {
            payTabs.forEach(function (t) {
                t.classList.remove("active");
            });
            tab.classList.add("active");

            const method = tab.dataset.method;
            paymentMethodInput.value = method;

            if (method === "UPI") {
                upiFields.classList.remove("hidden");
                cardFields.classList.add("hidden");
            } else {
                upiFields.classList.add("hidden");
                cardFields.classList.remove("hidden");
            }
        });
    });

    // Fake payment validation + short processing animation before submitting form.
    bookingForm.addEventListener("submit", function (event) {
        const method = paymentMethodInput.value;

        if (selectedSeats.length === 0) {
            event.preventDefault();
            alert("Please select at least one seat.");
            return;
        }

        if (method === "UPI") {
            const upiId = document.getElementById("upiId").value.trim();
            if (!upiId || !upiId.includes("@")) {
                event.preventDefault();
                alert("Please enter a valid demo UPI ID (example: student@upi).");
                return;
            }
        } else {
            const cardNumber = document.getElementById("cardNumber").value.replace(/\s+/g, "");
            const cardExpiry = document.getElementById("cardExpiry").value.trim();
            const cardCvv = document.getElementById("cardCvv").value.trim();
            if (cardNumber.length < 12 || cardExpiry.length < 4 || cardCvv.length < 3) {
                event.preventDefault();
                alert("Please enter valid demo card details.");
                return;
            }
        }

        // Prevent immediate submit once to show realistic payment processing.
        if (!bookingForm.dataset.submitted) {
            event.preventDefault();
            bookingForm.dataset.submitted = "true";
            confirmPayBtn.disabled = true;
            backToSeatsBtn.disabled = true;
            paymentProcessing.classList.remove("hidden");

            setTimeout(function () {
                bookingForm.submit();
            }, 1200);
        }
    });
});
