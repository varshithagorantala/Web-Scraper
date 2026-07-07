const price = document.getElementById("priceChart");

if(price){

new Chart(price,{

type:"line",

data:{

labels:["Jan","Feb","Mar","Apr","May","Jun"],

datasets:[{

label:"Average Price",

data:[25,30,35,28,40,38],

fill:true,

tension:.4

}]

}

});

}

const rating=document.getElementById("ratingChart");

if(rating){

new Chart(rating,{

type:"doughnut",

data:{

labels:["5★","4★","3★"],

datasets:[{

data:[60,30,10]

}]

}

});

}