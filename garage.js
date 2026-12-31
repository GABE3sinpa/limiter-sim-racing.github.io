/* GARAGE DATA: setups for sale and free paints.
   To add an item, copy one of the examples below (remove the // at the start of each line) and fill it in.

   Setups:  { title, car, series, detail, price, image, description, buyUrl }
   Paints:  { title, car, detail, image, description, downloadUrl }

     title        name shown on the card
     car          for example "Ford Mustang Next Gen"
     series       for example "e-NASCAR Cup Series"
     detail       track, season or week, for example "Daytona, 2027 Season 1"
     price        for example "$12"
     image        optional, for example "assets/img/med-side-day.jpg"
     description  one or two sentences
     buyUrl       link to buy (Gumroad, Stripe Payment Link, Ko-fi). Must start with https://
     downloadUrl  link to download a paint. Must start with https://  */
window.GARAGE = {
  setups: [
    // { title: "Daytona Race Setup", car: "Ford Mustang Next Gen", series: "e-NASCAR Cup Series", detail: "Daytona, 2027 Season 1", price: "$12", image: "assets/img/med-side-day.jpg", description: "Race setup built for drafting and traffic.", buyUrl: "https://example.com/buy" },
  ],
  paints: [
    // { title: "No. 21 Limiter Mustang", car: "Ford Mustang Next Gen", detail: "2027 season livery", image: "assets/img/med-front-quarter-day.jpg", description: "The car we race.", downloadUrl: "https://example.com/paint" },
  ]
};
