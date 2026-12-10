const API_URL = window.FOODSPHERE_API_URL || "http://127.0.0.1:8000";
const $ = (id) => document.getElementById(id);
let latestRestaurants = [];
let selected = new Set();
let chosenRestaurant = null;
let priceComparisonComplete = false;
let currentSearchDish = "";
let chatHistory = [];

async function api(path, options={}) {
  const response = await fetch(`${API_URL}${path}`, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json().catch(()=>({detail:"Invalid server response"}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}
function el(tag, cls, text) { const n=document.createElement(tag); if(cls)n.className=cls; if(text!==undefined)n.textContent=text; return n; }
function showError(target, error) { target.className="output error"; target.textContent=error.message || String(error); }

$("search-form").addEventListener("submit", async e=>{
  e.preventDefault(); const query=$("search-query").value.trim(); const results=$("restaurant-results");
  results.replaceChildren(el("p","meta","Searching OpenStreetMap...")); selected.clear(); updateSelection();
  try {
    const data=await api("/discover",{method:"POST",body:JSON.stringify({query,city:"Coimbatore",limit:5})});
    latestRestaurants=data.restaurants || [];
    const parsedDish=data.parsed_intent?.dish || "";
    currentSearchDish=parsedDish;
    renderRestaurants(latestRestaurants);
    $("search-meta").textContent=`${data.total_results} matches · ${data.source}`;
  } catch(err){results.replaceChildren(el("p","error",err.message));}
});
function renderRestaurants(items) {
  const root=$("restaurant-results"); root.replaceChildren();
  if(!items.length){root.append(el("p","empty","No matching restaurants found. Try a broader query."));return;}
  items.forEach((r,i)=>{
    const card=el("article","restaurant-card");
    const head=el("div","card-head"); head.append(el("span","number",String(i+1).padStart(2,"0")),el("h3","",r.name)); card.append(head);
    card.append(el("p","cuisine",r.cuisine || "Cuisine not listed"));
    card.append(el("p","details",`${r.amenity || "Food place"} · ${r.city || "Coimbatore"}`));
    card.append(el("p","source",r.source || "Source not specified"));
    if(r.opening_hours) card.append(el("p","details",`Opening hours: ${r.opening_hours}`));
    const label=el("label","select-label"); const cb=el("input"); cb.type="checkbox"; cb.checked=selected.has(r.name);
    cb.addEventListener("change",()=>{if(cb.checked){if(selected.size>=5){cb.checked=false;return;}selected.add(r.name);}else selected.delete(r.name);updateSelection();});
    label.append(cb,document.createTextNode(" Select for comparison")); card.append(label);
    root.append(card);
  });
  $("similar-btn").disabled=!items.length;
}
function updateSelection(){ $("selection-count").textContent=`${selected.size} of up to 5 selected`; $("compare-btn").disabled=selected.size<1; $("compare-btn").textContent=`Compare selected (${selected.size}/5)`; }
$("compare-btn").addEventListener("click",async()=>{
  const out=$("comparison-output"); out.textContent="Comparing...";
  try{const data=await api("/restaurants/compare",{method:"POST",body:JSON.stringify({restaurant_names:[...selected]})});
    out.className="output"; const table=el("table","data-table"); const headers=["Restaurant","Cuisine","Location coordinates","Amenity"];
    const tr=el("tr"); headers.forEach(h=>tr.append(el("th","",h)));table.append(tr);
    chosenRestaurant=null; priceComparisonComplete=false; updateJourney();
    data.comparison.forEach(r=>{const row=el("tr");[r.name,r.cuisine||"Not available",r.latitude!=null&&r.longitude!=null?`${r.latitude}, ${r.longitude}`:"Not available",r.amenity||"Not available"].forEach(v=>row.append(el("td","",String(v))));const action=el("td");const choose=el("button","secondary","Choose this restaurant");choose.type="button";choose.addEventListener("click",()=>chooseRestaurant(r.name));action.append(choose);row.append(action);table.append(row);});
    const header=table.querySelector("tr");header.append(el("th","","Your choice"));
    out.replaceChildren(table); if(data.matched!==selected.size)out.append(el("p","meta",data.message||"Some selected restaurants were not found."));
  }catch(err){showError(out,err);}
});
$("similar-btn").addEventListener("click", async () => {
  if (!latestRestaurants.length) return;
  const base = latestRestaurants[0].name;
  const out = $("restaurant-results");
  const button = $("similar-btn");
  button.disabled = true;
  button.textContent = "Finding two more...";

  try {
    const params = new URLSearchParams({ restaurant_name: base, top_n: "2" });
    // Exclude every restaurant already shown in the first five results.
    latestRestaurants.forEach(restaurant => {
      if (restaurant.name) params.append("exclude_names", restaurant.name);
    });
    const data = await api(`/restaurants/similar?${params.toString()}`);
    const wrap = el("div", "similar-block");
    wrap.append(el("h3", "", `Two more restaurants similar to ${base}`));

    if (!data.recommendations || data.recommendations.length === 0) {
      wrap.append(el("p", "empty", "No additional similar restaurants were found in the current dataset."));
    } else {
      data.recommendations.forEach((restaurant, index) => {
        const card = el("article", "restaurant-card similar-result-card");
        const head = el("div", "card-head");
        head.append(
          el("span", "number", String(index + 6).padStart(2, "0")),
          el("h3", "", restaurant.name)
        );
        card.append(head);
        card.append(el("p", "cuisine", restaurant.cuisine || "Cuisine not listed"));
        card.append(el("p", "details", restaurant.amenity || "Food place"));
        card.append(el("p", "details", `Similarity score: ${restaurant.similarity_score}`));
        if (restaurant.distance_km != null) {
          card.append(el("p", "details", `${restaurant.distance_km} km from ${base}`));
        }
        card.append(el("p", "source", restaurant.recommendation_reason || "Recommended by cuisine similarity"));

        const label = el("label", "select-label");
        const checkbox = el("input");
        checkbox.type = "checkbox";
        checkbox.checked = selected.has(restaurant.name);
        checkbox.addEventListener("change", () => {
          if (checkbox.checked) {
            if (selected.size >= 5) {
              checkbox.checked = false;
              return;
            }
            selected.add(restaurant.name);
          } else {
            selected.delete(restaurant.name);
          }
          updateSelection();
        });
        label.append(checkbox, document.createTextNode(" Select for comparison"));
        card.append(label);
        wrap.append(card);
      });
    }
    out.append(wrap);
  } catch (err) {
    out.append(el("p", "error", err.message));
  } finally {
    button.disabled = false;
    button.textContent = "Find similar restaurants";
  }
});
function chooseRestaurant(name){
  chosenRestaurant=name; priceComparisonComplete=false;
  $("price-restaurant").value=name; $("review-restaurant").value=name;
  $("price-item").value=currentSearchDish; $("price-output").className="output empty";
  $("price-output").textContent=currentSearchDish ? `Your searched dish, ${currentSearchDish}, has been carried forward. You can edit it if needed.` : "Enter the food item you want to order, then compare the demo prices.";
  $("chosen-restaurant").className="output";
  $("chosen-restaurant").textContent=`Selected restaurant: ${name}`;
  updateJourney(); document.querySelector('#prices').scrollIntoView({behavior:"smooth",block:"start"});
}
function updateJourney(){
  $("price-submit").disabled=!chosenRestaurant;
  $("review-submit").disabled=!(chosenRestaurant&&priceComparisonComplete);
  $("review-text").disabled=!(chosenRestaurant&&priceComparisonComplete);
  $("load-reviews").disabled=!chosenRestaurant;
  if(!chosenRestaurant){$("review-gate").textContent="Choose one restaurant from your comparison first.";}
  else if(!priceComparisonComplete){$("review-gate").textContent=`Selected: ${chosenRestaurant}. Compare the food prices first; after your meal, confirm below to unlock your review.`;}
  else{$("review-gate").replaceChildren(el("p","positive",`Selected restaurant: ${chosenRestaurant}`));const confirm=el("button","secondary","I've ordered and eaten here — write my review");confirm.type="button";confirm.addEventListener("click",()=>{$("review-text").disabled=false;$("review-submit").disabled=false;$("review-text").focus();$("review-gate").textContent="You can now write and submit your review.";document.querySelector('#reviews').scrollIntoView({behavior:"smooth",block:"start"});});$("review-gate").append(confirm);}
}
$("price-form").addEventListener("submit",async e=>{
 e.preventDefault();if(!chosenRestaurant)return;
 const out=$("price-output");out.textContent="Comparing illustrative prices...";
 try{const d=await api("/prices/compare",{method:"POST",body:JSON.stringify({item_name:$("price-item").value,restaurant_name:chosenRestaurant})});
  out.className="output";out.replaceChildren(el("strong","warning",d.notice));
  const row=el("div","price-row");
  d.platforms.forEach(p=>{const c=el("div","price-card");c.append(el("span","meta",p.platform),el("h3","",`₹${Number(p.price_inr).toFixed(2)}`));if(p.platform===d.cheapest_platform)c.append(el("strong","positive","Lowest demo price"));row.append(c);});
  out.append(row,el("p","positive",`Lowest illustrative price: ${d.cheapest_platform} · ₹${Number(d.cheapest_price_inr).toFixed(2)}`),el("p","details",`Difference between highest and lowest demo prices: ₹${Number(d.difference_inr).toFixed(2)}`),el("p","meta",d.message));
  const links=el("div","toolbar");
  const searchText=`${$("price-item").value.trim()} ${chosenRestaurant}`.trim();
  const sw=el("a","secondary","Search this food on Swiggy");sw.href=`https://www.swiggy.com/search?query=${encodeURIComponent(searchText)}`;sw.target="_blank";sw.rel="noopener noreferrer";
  const zo=el("a","secondary","Search this food on Zomato");zo.href=`https://www.zomato.com/search?query=${encodeURIComponent(searchText)}`;zo.target="_blank";zo.rel="noopener noreferrer";
  links.append(sw,zo);out.append(links,el("p","meta","These links pass the selected dish and restaurant as a search query where the platform supports it. They are not guaranteed restaurant-specific deep links. Verify the restaurant, item, availability, delivery fee and final price in the app."));
  priceComparisonComplete=true;updateJourney();
 }catch(err){showError(out,err);}
});
$("review-form").addEventListener("submit",async e=>{
 e.preventDefault();if(!chosenRestaurant||!priceComparisonComplete)return;
 const out=$("review-output");out.textContent="Analysing and saving your review...";
 try{const d=await api("/reviews",{method:"POST",body:JSON.stringify({restaurant_name:chosenRestaurant,review_text:$("review-text").value})});
  out.className="output";out.replaceChildren(el("strong",d.sentiment==="Positive"?"positive":"negative",`${d.sentiment} · ${(d.confidence*100).toFixed(1)}% confidence`),el("p","meta",`Saved for ${d.restaurant_name} · ${d.model_source}`));$("review-text").value="";await loadReviewHistory();
 }catch(err){showError(out,err);}
});
async function loadReviewHistory(){
 if(!chosenRestaurant)return;
 const root=$("review-history");root.textContent="Loading reviews...";
 try{const d=await api(`/reviews?restaurant_name=${encodeURIComponent(chosenRestaurant)}`);root.replaceChildren(el("h3","","Previous reviews for "+chosenRestaurant));
  if(!d.reviews.length){root.append(el("p","meta","No saved reviews for this restaurant yet."));return;}
  d.reviews.forEach(r=>{const item=el("div","review-item");item.append(el("b","",`${r.sentiment} · ${Math.round(r.confidence*100)}%`),el("p","",r.review_text),el("small","meta",r.created_at));root.append(item);});
 }catch(err){root.textContent=err.message;}
}
$("load-reviews").addEventListener("click",loadReviewHistory);
function addChat(role,text){const bubble=el("div",`bubble ${role}`,text);$("chat-messages").append(bubble);bubble.scrollIntoView({block:"nearest"});return bubble;}
$("chat-form").addEventListener("submit",async e=>{
 e.preventDefault();const message=$("user-input").value.trim();if(!message)return;
 addChat("user",message);$("user-input").value="";const pending=addChat("assistant","Thinking...");
 try{const d=await api("/chat",{method:"POST",body:JSON.stringify({message,chat_history:chatHistory.slice(-10)})});pending.textContent=d.ai_response;
 chatHistory.push({role:"user",content:message},{role:"assistant",content:d.ai_response});
 (d.tool_results||[]).forEach(t=>(t.data||[]).forEach(r=>pending.append(el("p","details",`${r.name||r.r_name||r.item||"Result"} ${r.price!=null?`· ₹${r.price}`:""} ${r.cuisine?`· ${r.cuisine}`:""}`))));
 }catch(err){pending.textContent=err.message;}
});
