// ============================
// Dashboard Data
// ============================


async function loadDashboard(){


const res = await fetch("/api/dashboard");

const data = await res.json();



if(document.getElementById("dashBooks")){


document.getElementById("dashBooks").innerText =
data.total_books;


document.getElementById("avgPrice").innerText =
"£ " + data.avg_price;
let table = document.getElementById("recentBooks");

if (table) {

    table.innerHTML = "";

    data.recent_books.forEach(book => {

        table.innerHTML += `
        <tr>
            <td>${book.title}</td>
            <td>${book.price}</td>
            <td>${book.rating}</td>
            <td>${book.availability}</td>
        </tr>
        `;

    });



}
}
}



if(document.getElementById("dashBooks")){

loadDashboard();

}









// ============================
// Analytics Charts
// ============================


async function loadAnalyticsCharts(){


const res =
await fetch("/api/analytics");


const data =
await res.json();



if(document.getElementById("analyticsBooks")){


document.getElementById("analyticsBooks").innerText =
data.total_books;


document.getElementById("analyticsCategories").innerText =
data.categories.length;


}
if(document.getElementById("minPrice")){

    document.getElementById("minPrice").innerText =
    "£" + data.min_price;

}

if(document.getElementById("maxPrice")){

    document.getElementById("maxPrice").innerText =
    "£" + data.max_price;

}
if(document.getElementById("collectionValue")){

    document.getElementById("collectionValue").innerText =
    "£" + data.collection_value;

}

if(document.getElementById("priceRange")){

    document.getElementById("priceRange").innerText =
    "£" + data.price_range;

}
if(document.getElementById("statsAvg")){

    document.getElementById("statsAvg").innerText =
    "£" + data.avg_price;

}

if(document.getElementById("statsMin")){

    document.getElementById("statsMin").innerText =
    "£" + data.min_price;

}

if(document.getElementById("statsMax")){

    document.getElementById("statsMax").innerText =
    "£" + data.max_price;

}

if(document.getElementById("statsCollection")){

    document.getElementById("statsCollection").innerText =
    "£" + data.collection_value;

}

if(document.getElementById("statsRange")){

    document.getElementById("statsRange").innerText =
    "£" + data.price_range;

}
const ratingTable =
document.getElementById("ratingSummary");

if(ratingTable){

    ratingTable.innerHTML = "";

    let maxIndex = 0;

    for(let i=1;i<data.counts.length;i++){

        if(data.counts[i] > data.counts[maxIndex]){

            maxIndex = i;

        }

    }

    data.categories.forEach((rating,index)=>{

        ratingTable.innerHTML += `

        <tr>

            <td>⭐ ${rating}</td>

            <td>${data.counts[index]} Books</td>

        </tr>

        `;

    });

    ratingTable.innerHTML += `

        <tr>

            <td><b>🏆 Most Popular</b></td>

            <td><b>${data.categories[maxIndex]}</b></td>

        </tr>

        <tr>

            <td><b>📚 Rating Types</b></td>

            <td><b>${data.categories.length}</b></td>

        </tr>

    `;

}
}

// 👆 PASTE ENDS HERE

if(document.getElementById("ratingSummary")){

    loadAnalyticsCharts();

}

async function loadTopExpensiveBooks(){

    const response =
    await fetch("/api/top-expensive");

    const books =
    await response.json();

    const table =
    document.getElementById("topExpensiveBooks");

    if(!table) return;

    table.innerHTML = "";

    books.forEach((book,index)=>{

        let medal = index + 1;

        if(index==0) medal = "🥇";
        else if(index==1) medal = "🥈";
        else if(index==2) medal = "🥉";

        table.innerHTML += `

        <tr>

            <td>${medal}</td>

            <td>
                <img
                    src="${book.image}"
                    width="45"
                    style="border-radius:6px;">
            </td>

            <td>${book.title}</td>

            <td>${book.price}</td>

        </tr>

        `;

    });

}
if(document.getElementById("topExpensiveBooks")){

    loadTopExpensiveBooks();

}









// ============================
// Books Cards
// ============================


// ==========================
// Books Page Loader
// ==========================

let currentPage = 1;

async function loadBooksPage(){

    let search =
    document.getElementById("searchBox")?.value || "";

    let rating =
    document.getElementById("ratingFilter")?.value || "";

    let price =
    document.getElementById("priceFilter")?.value || "";

    let response =
    await fetch(
        `/api/books?page=${currentPage}&search=${encodeURIComponent(search)}&rating=${encodeURIComponent(rating)}&price=${encodeURIComponent(price)}`
    );

    let data =
    await response.json();




    console.log(data);



    let container =
    document.getElementById("booksContainer");



    if(container){


        container.innerHTML = "";



        data.data.forEach(book => {


            container.innerHTML += `


            <div class="col-lg-4 col-md-6">


            <div class="book-card">


            <div class="book-cover">

    <img src="${book.image}" alt="${book.title}">

</div>



            <h5>
            ${book.title}
            </h5>



            <div class="book-info">


            <span>
            💰 ${book.price}
            </span>


            <span>
            ⭐ ${book.rating}
            </span>


            <span>
            📦 ${book.availability}
            </span>


            </div>



            </div>


            </div>


            `;


        });


    }

    if(document.getElementById("pageNumber")){

    document.getElementById("pageNumber").innerText =
    `${data.page} / ${data.total_pages}`;

}

    


}





if(document.getElementById("booksContainer")){


    loadBooksPage();



    document
    .getElementById("searchBox")
    ?.addEventListener(
        "keyup",
        ()=>{

            currentPage = 1;

            loadBooksPage();

        }
    );
    document
.getElementById("ratingFilter")
?.addEventListener(
    "change",
    ()=>{

        currentPage = 1;

        loadBooksPage();

    }
);
document
.getElementById("priceFilter")
?.addEventListener(
    "change",
    ()=>{

        currentPage = 1;

        loadBooksPage();

    }
);



    document
    .getElementById("nextBtn")
    ?.addEventListener(
        "click",
        ()=>{

            currentPage++;

            loadBooksPage();

        }
    );



    document
    .getElementById("prevBtn")
    ?.addEventListener(
        "click",
        ()=>{


            if(currentPage > 1){

                currentPage--;

                loadBooksPage();

            }


        }
    );


}
async function runScraper(){

    let button = event.target;

    button.disabled = true;

    button.innerHTML = `
    <span class="spinner-border spinner-border-sm"></span>
    Running...
    `;

    let response = await fetch("/run-scraper");

    let data = await response.json();

    let toast = document.getElementById("toastMessage");

toast.innerHTML =
`✅ Scraper completed! ${data.books_added} books added.`;

toast.classList.add("show");

setTimeout(()=>{

    toast.classList.remove("show");

},3000);

    button.disabled = false;

    button.innerHTML = `
    <i class="bi bi-arrow-repeat"></i>
    Run Scraper
    `;

    loadDashboard();

}
// ==========================
// Dark Mode
// ==========================


function toggleDarkMode(){


document.body.classList.toggle("dark");



localStorage.setItem(

"theme",

document.body.classList.contains("dark")
?
"dark"
:
"light"

);


}





if(
localStorage.getItem("theme")
===
"dark"
){

document.body.classList.add("dark");

}
async function loadAdvancedAnalytics(){


let res =
await fetch("/api/analytics");


let data =
await res.json();



if(document.getElementById("totalBooks")){


document.getElementById("totalBooks").innerText =
data.total_books;



document.getElementById("avgPrice").innerText =
"£ "+data.avg_price;



document.getElementById("expensiveBook").innerText =
data.expensive.title;



document.getElementById("cheapBook").innerText =
data.cheapest.title;


}



}



if(document.getElementById("totalBooks")){

loadAdvancedAnalytics();

}
async function loadPriceChart(){


const res =
await fetch("/api/analytics");


const data =
await res.json();



if(document.getElementById("priceChart")){


new Chart(

document.getElementById("priceChart"),

{


type:"bar",


data:{


labels:data.price_labels,


datasets:[{


label:"Books",

data:data.price_counts


}]


},


options:{


responsive:true


}


}

);


}



}



if(document.getElementById("priceChart")){


loadPriceChart();


}
async function loadRatingChart() {

    const res = await fetch("/api/dashboard");
    const data = await res.json();

    const canvas = document.getElementById("ratingChart");

    if (!canvas) return;
    console.log(data.ratings);
console.log(data.rating_counts);
const centerText = {
    id: "centerText",
    afterDraw(chart) {

        const { ctx } = chart;

        const meta = chart.getDatasetMeta(0);

        if (!meta.data.length) return;

        const x = meta.data[0].x;
        const y = meta.data[0].y;

        ctx.save();

        ctx.textAlign = "center";

        ctx.fillStyle = "#111827";

        ctx.font = "bold 34px Arial";
        ctx.fillText(data.total_books, x, y - 12);

        
        ctx.fillStyle = "#6b7280";
        ctx.font = "16px Arial";
        ctx.fillText("Total Books", x, y + 15);

        ctx.fillStyle = "#fbbf24";
        ctx.font = "20px Arial";
        ctx.fillText("★★★★★", x, y + 42);


        ctx.restore();
    }
};
    new Chart(canvas,{

    plugins:[centerText],

        type: "doughnut",

        data: {

            labels: data.ratings,

            datasets: [{

                data: data.rating_counts,

                backgroundColor: [

                    "#ff4d6d",
                    "#ff922b",
                    "#ffd43b",
                    "#12d6a3",
                    "#845ef7"

                ],

                borderWidth: 0,

                hoverOffset: 15

            }]

        },

        options: {

            responsive: true,

            cutout: "75%",

            plugins: {

                legend: {

                    position: "right",

                    labels: {

                        color: "#000000",

                        padding: 20,

                        font: {

                            size: 14,
                            weight:"bold"

                        }

                    }

                }

            },

            animation: {

                animateRotate: true,

                duration: 1800

            }

        }

    });

}

if(document.getElementById("ratingChart")){

    loadRatingChart();

}