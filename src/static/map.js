// Draws the shark sightings map on the /map/ page.
// The server puts the chosen species' sightings into the page as JSON
// (in the <script id="sighting-points"> tag), and this file draws them.
// The zone shapes are bigger, so they are loaded separately from /map/zones.

(function () {
  // Picking a species in the dropdown reloads the page for that species,
  // so the user doesn't have to press the button.
  var picker = document.getElementById("species_id");
  picker.addEventListener("change", function () {
    // requestSubmit() acts like pressing the button, so the "submit" code below runs
    document.getElementById("map-picker").requestSubmit();
  });

  // Reloading would jump back to the top of the page. So just before it
  // reloads, save how far down the user has scrolled, then go back there on the
  // new page. The saved spot is erased after one use, so opening the map from
  // the menu still starts at the top.
  document.getElementById("map-picker").addEventListener("submit", function () {
    sessionStorage.setItem("map-scroll", window.scrollY);
  });
  // DOMContentLoaded means the whole page is there, so it is tall enough to scroll
  document.addEventListener("DOMContentLoaded", function () {
    try {
      var savedScroll = sessionStorage.getItem("map-scroll");
      sessionStorage.removeItem("map-scroll");
      if (savedScroll !== null) {
        window.scrollTo(0, Number(savedScroll));
      }
    } catch (error) {
      console.warn("Couldn't restore the scroll position:", error);
    }
  });

  var mapBox = document.getElementById("map");
  if (typeof L === "undefined") {
    // Leaflet didn't load (for example, no internet connection)
    mapBox.textContent = "The map couldn't load. Check your internet connection.";
    return;
  }

  // Start with a view of the whole world. preferCanvas draws the zones as one
  // picture, which is faster than a separate page element for every square.
  var map = L.map("map", { worldCopyJump: true, preferCanvas: true }).setView([20, 0], 2);

  // The background map pictures ("tiles") come from OpenStreetMap
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

  var points = JSON.parse(document.getElementById("sighting-points").textContent);
  var markers = [];

  points.forEach(function (p) {
    // Build the popup with textContent instead of HTML strings, so text
    // typed into a sighting is always shown as plain text.
    var popup = document.createElement("div");
    var title = document.createElement("strong");
    title.textContent = p.location;
    popup.appendChild(title);
    popup.appendChild(document.createElement("br"));
    popup.appendChild(document.createTextNode(p.date));
    if (p.length_m) {
      popup.appendChild(document.createElement("br"));
      popup.appendChild(document.createTextNode("Est. length: " + p.length_m + " m"));
    }

    markers.push(L.marker([p.lat, p.lon]).bindPopup(popup).addTo(map));
  });

  // Zoom the map so every sighting fits on screen
  if (markers.length === 1) {
    map.setView(markers[0].getLatLng(), 6);
  } else if (markers.length > 1) {
    map.fitBounds(L.featureGroup(markers).getBounds(), { padding: [30, 30], maxZoom: 8 });
  }

  // --- Zones ---
  var toggles = document.getElementById("zone-toggles");
  if (!toggles) {
    return; // no species chosen yet
  }
  // Zone types with no data have disabled checkboxes, so they are skipped
  var checkboxes = toggles.querySelectorAll("input:enabled");
  if (checkboxes.length === 0) {
    return;
  }

  fetch(toggles.dataset.url)
    .then(function (response) {
      if (!response.ok) {
        throw new Error("Zones request failed: " + response.status);
      }
      return response.json();
    })
    .then(function (shapesByType) {
      checkboxes.forEach(function (checkbox, i) {
        // A "pane" is a level of the map. Giving each zone type its own keeps
        // nursery areas above the squares, and both below the pins (level 600).
        var pane = "zones-" + i;
        map.createPane(pane).style.zIndex = 410 + i;

        var layer = L.geoJSON(shapesByType[checkbox.value] || [], {
          pane: pane,
          interactive: false, // clicks go to the map and pins, not the zones
          style: { color: checkbox.dataset.color, weight: 1, fillOpacity: 0.35 }
        });

        function showOrHide() {
          if (checkbox.checked) {
            layer.addTo(map);
          } else {
            layer.remove();
          }
        }
        checkbox.addEventListener("change", showOrHide);
        showOrHide();
      });
    })
    .catch(function (error) {
      // The pins are already drawn, so only the zones are missing
      console.error(error);
      var status = document.getElementById("zone-status");
      status.textContent = "The zones couldn't load. Reload the page to try again.";
      status.hidden = false;
    });
})();
