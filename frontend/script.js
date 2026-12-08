
console.log("FoodSphere page loaded");

const API_URL = "http://127.0.0.1:8000";

const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatMessages = document.getElementById("chat-messages");
const sendButton = document.getElementById("send-button");
const newChatButton = document.getElementById("new-chat");

let chatHistory = [];

// Display a message in the chat
function displayMessage(content, role) {
    const messageDiv = document.createElement("div");

    messageDiv.classList.add(
        "message",
        role === "user" ? "user-message" : "assistant-message"
    );

    messageDiv.textContent = content;
    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Safely display text inside HTML cards
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

// Send a message through the normal chat form
async function submitSuggestedMessage(message) {
    userInput.value = message;
    chatForm.requestSubmit();
}

// Display comparison table
function displayComparisonTable(comparison) {
    if (!Array.isArray(comparison) || comparison.length === 0) {
        displayMessage("No comparison data available.", "assistant");
        return;
    }

    const fields = [
        { key: "name", label: "Restaurant" },
        { key: "cuisine", label: "Cuisine" },
        { key: "latitude", label: "Latitude" },
        { key: "longitude", label: "Longitude" },
        { key: "distance_from_next_km", label: "Distance (km)" }
    ];

    const table = document.createElement("table");
    table.classList.add("comparison-table");

    const header = document.createElement("tr");

    header.innerHTML =
        "<th>Detail</th>" +
        comparison.map(item =>
            `<th>${escapeHTML(item.name)}</th>`
        ).join("");

    table.appendChild(header);

    fields.slice(1).forEach(field => {
        const row = document.createElement("tr");

        row.innerHTML =
            `<td>${field.label}</td>` +
            comparison.map(item =>
                `<td>${escapeHTML(String(item[field.key] ?? "N/A"))}</td>`
            ).join("");

        table.appendChild(row);
    });

    const container = document.createElement("div");
    container.classList.add("comparison-container");

    const heading = document.createElement("h3");
    heading.textContent = "Restaurant Comparison";

    container.appendChild(heading);
    container.appendChild(table);
    chatMessages.appendChild(container);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Display restaurant and food results
function displayToolResults(toolResults) {
    if (!toolResults || toolResults.length === 0) return;

    const selectedRestaurants = new Set();
    let hasRestaurants = false;

    const actionContainer = document.createElement("div");
    actionContainer.classList.add("result-actions");

    const compareButton = document.createElement("button");
    compareButton.type = "button";
    compareButton.textContent = "Compare Selected Restaurants";
    compareButton.classList.add("suggestion-button");
    compareButton.disabled = true;

    compareButton.addEventListener("click", async () => {
        if (selectedRestaurants.size < 2) return;

        compareButton.disabled = true;
        compareButton.textContent = "Comparing...";

        try {
            const names = [...selectedRestaurants].join(",");

            const response = await fetch(
                `${API_URL}/restaurants/compare?names=${encodeURIComponent(names)}`
            );

            if (!response.ok) {
                throw new Error("Restaurant comparison failed.");
            }

            const data = await response.json();
            displayComparisonTable(data.comparison);

        } catch (error) {
            displayMessage(
                "Unable to compare restaurants. Please try again.",
                "assistant"
            );

            console.error(error);

        } finally {
            compareButton.disabled = selectedRestaurants.size < 2;
            compareButton.textContent = "Compare Selected Restaurants";
        }
    });

    toolResults.forEach(toolResult => {
        const items = toolResult.data;

        if (!Array.isArray(items) || items.length === 0) return;

        items.forEach(item => {
            const card = document.createElement("div");
            card.classList.add("result-card");

            // Restaurant search results
            if (toolResult.tool_name === "search_restaurants") {
                hasRestaurants = true;

                card.innerHTML = `
                    <h3>${escapeHTML(item.name || "Restaurant")}</h3>
                    <p>Cuisine: ${escapeHTML(item.cuisine || "Not available")}</p>
                `;

                // Select restaurant for comparison
                const label = document.createElement("label");
                const checkbox = document.createElement("input");

                checkbox.type = "checkbox";
                checkbox.classList.add("restaurant-select");

                label.appendChild(checkbox);
                label.appendChild(
                    document.createTextNode(" Select for comparison")
                );

                card.appendChild(label);

                checkbox.addEventListener("change", () => {
                    if (checkbox.checked) {
                        selectedRestaurants.add(item.name);
                    } else {
                        selectedRestaurants.delete(item.name);
                    }

                    compareButton.disabled = selectedRestaurants.size < 2;
                });

                // Find similar restaurants
                const recommendButton = document.createElement("button");

                recommendButton.type = "button";
                recommendButton.textContent = "Find Similar Restaurants";
                recommendButton.classList.add("suggestion-button");

                const recommendationContainer = document.createElement("div");
                recommendationContainer.classList.add("recommendation-container");

                recommendButton.addEventListener("click", async () => {
                    recommendButton.disabled = true;
                    recommendButton.textContent = "Finding recommendations...";

                    try {
                        const response = await fetch(
                            `${API_URL}/restaurants/recommend?restaurant_name=${encodeURIComponent(item.name)}&top_n=5`
                        );

                        if (!response.ok) {
                            throw new Error("Recommendation request failed.");
                        }

                        const data = await response.json();

                        recommendationContainer.innerHTML = "";

                        if (
                            !data.recommendations ||
                            data.recommendations.length === 0
                        ) {
                            recommendationContainer.textContent =
                                "No similar restaurants found.";

                        } else {
                            const heading = document.createElement("h4");
                            heading.textContent = "Recommended Restaurants";

                            recommendationContainer.appendChild(heading);

                            const table = document.createElement("table");
                            table.classList.add("comparison-table");

                            table.innerHTML = `
                                <thead>
                                    <tr>
                                        <th>Restaurant</th>
                                        <th>Cuisine</th>
                                        <th>Similarity</th>
                                        <th>Distance (km)</th>
                                        <th>Why recommended?</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    ${data.recommendations.map(restaurant => `
                                        <tr>
                                            <td>${escapeHTML(restaurant.name)}</td>
                                            <td>${escapeHTML(restaurant.cuisine || "Not available")}</td>
                                            <td>${escapeHTML(String(restaurant.similarity_score))}</td>
                                            <td>
                                                ${restaurant.distance_km !== null
                                                    ? escapeHTML(String(restaurant.distance_km))
                                                    : "Not available"}
                                            </td>
                                            <td>${escapeHTML(restaurant.recommendation_reason || "Not available")}</td>
                                        </tr>
                                    `).join("")}
                                </tbody>
                            `;

                            recommendationContainer.appendChild(table);
                        }

                    } catch (error) {
                        recommendationContainer.textContent =
                            "Unable to find recommendations. Please try again.";

                        console.error(error);

                    } finally {
                        recommendButton.disabled = false;
                        recommendButton.textContent = "Find Similar Restaurants";
                    }
                });

                card.appendChild(recommendButton);
                card.appendChild(recommendationContainer);

                // Customer review section
                const reviewSection = document.createElement("div");
                reviewSection.classList.add("review-form");

                reviewSection.innerHTML = `
                    <h4>Write a Review</h4>

                    <textarea
                        class="review-input"
                        placeholder="Share your experience..."
                        minlength="3"
                        maxlength="2000"
                        required
                    ></textarea>

                    <button type="button" class="suggestion-button">
                        Submit Review
                    </button>

                    <p class="review-status"></p>
                `;

                const reviewInput =
                    reviewSection.querySelector(".review-input");

                const status =
                    reviewSection.querySelector(".review-status");

                const submitReviewButton =
                    reviewSection.querySelector("button");

                submitReviewButton.addEventListener("click", async () => {
                    const reviewText = reviewInput.value.trim();

                    if (reviewText.length < 3) {
                        status.textContent =
                            "Please enter at least 3 characters.";
                        return;
                    }

                    submitReviewButton.disabled = true;
                    status.textContent = "Submitting review...";

                    try {
                        const response = await fetch(`${API_URL}/reviews`, {
                            method: "POST",
                            headers: {
                                "Content-Type": "application/json"
                            },
                            body: JSON.stringify({
                                restaurant_name: item.name,
                                review_text: reviewText
                            })
                        });

                        if (!response.ok) {
                            throw new Error("Review submission failed.");
                        }

                        const data = await response.json();

                        status.textContent =
                            `Review submitted! Sentiment: ${data.sentiment}`;

                        reviewInput.value = "";

                    } catch (error) {
                        status.textContent =
                            "Unable to submit review. Please try again.";

                        console.error(error);

                    } finally {
                        submitReviewButton.disabled = false;
                    }
                });

                card.appendChild(reviewSection);

            // Food menu search results
            } else if (toolResult.tool_name === "search_food_menu") {

                card.innerHTML = `
                    <h3>${escapeHTML(item.name || "Food item")}</h3>
                    <p>Restaurant: ${escapeHTML(item.r_name || "Not available")}</p>
                    <p>Price: ₹${escapeHTML(String(item.price ?? "Not available"))}</p>
                    <p>Category: ${escapeHTML(item.section || "Not available")}</p>
                    <p>${escapeHTML(item.desc || "")}</p>

                    ${item.restaurant_url ? `
                        <a href="${escapeHTML(item.restaurant_url)}"
                           target="_blank"
                           rel="noopener noreferrer">
                            View restaurant
                        </a>
                    ` : ""}
                `;

                const similarButton = document.createElement("button");

                similarButton.type = "button";
                similarButton.textContent = "Find Similar Food";
                similarButton.classList.add("suggestion-button");

                similarButton.addEventListener("click", () => {
                    submitSuggestedMessage(
                        `Find food items similar to ${item.name}`
                    );
                });

                card.appendChild(similarButton);

            } else {
                return;
            }

            chatMessages.appendChild(card);
        });
    });

    // Restaurant action buttons
    if (hasRestaurants) {
        const findRestaurantsButton = document.createElement("button");

        findRestaurantsButton.type = "button";
        findRestaurantsButton.textContent = "Find Restaurants";
        findRestaurantsButton.classList.add("suggestion-button");

        findRestaurantsButton.addEventListener("click", () => {
            submitSuggestedMessage("Find more restaurants in Coimbatore");
        });

        actionContainer.appendChild(compareButton);

        chatMessages.appendChild(actionContainer);
        chatMessages.appendChild(findRestaurantsButton);
    }

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Send a message to FastAPI
async function sendMessage(message) {
    sendButton.disabled = true;
    sendButton.textContent = "Thinking...";

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                chat_history: chatHistory.slice(-10)
            })
        });

        const data = await response.json();

        if (!response.ok) {
            console.error("FastAPI error:", data);

            const errorMessage = Array.isArray(data.detail)
                ? data.detail.map(error => error.msg).join("\n")
                : data.detail || "Unable to process your request.";

            displayMessage(errorMessage, "assistant");
            return;
        }

        displayMessage(data.ai_response, "assistant");
        displayToolResults(data.tool_results);

        // Keep recent conversation history manageable
        chatHistory.push(
            { role: "user", content: message },
            { role: "assistant", content: data.ai_response }
        );

        chatHistory = chatHistory.slice(-10);

    } catch (error) {
        displayMessage(
            "Sorry, something went wrong. Please try again.",
            "assistant"
        );

        console.error(error);

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send";
        userInput.focus();
    }
}

// Handle normal message submission
chatForm.addEventListener("submit", async event => {
    event.preventDefault();

    const message = userInput.value.trim();

    if (!message || sendButton.disabled) return;

    displayMessage(message, "user");
    userInput.value = "";

    await sendMessage(message);
});

// Start a new conversation
newChatButton.addEventListener("click", () => {
    chatHistory = [];
    chatMessages.innerHTML = "";

    displayMessage(
        "Hello! 👋 Welcome to FoodSphere AI. What would you like to eat today?",
        "assistant"
    );
});
