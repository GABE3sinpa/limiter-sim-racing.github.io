/* Season data for the NASCAR Cup page.
   Series: 2027 e-NASCAR Cup Series Championship, from the official 2027 schedule.

   To update results, edit the rows below after each race:
     grid:   your starting position, e.g. grid: 12
     finish: your finishing position, e.g. finish: 5
   The summary tiles and the "Next race" highlight update automatically.
   Rows with off: true are off weeks. Rows with chase: true are Chase races. */
window.SEASON = {
  name: "2027 e-NASCAR Cup Series Championship",
  events: [
    { date: "2027-02-28", name: "Clash at Daytona", grid: null, finish: null },
    { date: "2027-03-07", name: "Daytona 500", grid: null, finish: null },
    { date: "2027-03-14", name: "EchoPark", grid: null, finish: null },
    { date: "2027-03-21", name: "COTA", grid: null, finish: null },
    { date: "2027-03-28", name: "Phoenix", grid: null, finish: null },
    { date: "2027-04-04", name: "Las Vegas", grid: null, finish: null },
    { date: "2027-04-11", name: "Off week", off: true, grid: null, finish: null },
    { date: "2027-04-18", name: "Darlington", grid: null, finish: null },
    { date: "2027-04-25", name: "Bristol", grid: null, finish: null },
    { date: "2027-05-02", name: "Martinsville", grid: null, finish: null },
    { date: "2027-05-09", name: "Talladega", grid: null, finish: null },
    { date: "2027-05-16", name: "Texas", grid: null, finish: null },
    { date: "2027-05-23", name: "Kansas", grid: null, finish: null },
    { date: "2027-05-30", name: "Dover", grid: null, finish: null },
    { date: "2027-05-30", name: "All-Star Race at North Wilkesboro", grid: null, finish: null },
    { date: "2027-06-06", name: "Charlotte", grid: null, finish: null },
    { date: "2027-06-13", name: "Nashville", grid: null, finish: null },
    { date: "2027-06-20", name: "Pocono", grid: null, finish: null },
    { date: "2027-06-27", name: "Michigan", grid: null, finish: null },
    { date: "2027-07-04", name: "Chicagoland", grid: null, finish: null },
    { date: "2027-07-11", name: "Iowa", grid: null, finish: null },
    { date: "2027-07-18", name: "Sonoma", grid: null, finish: null },
    { date: "2027-07-25", name: "EchoPark", grid: null, finish: null },
    { date: "2027-08-01", name: "Indianapolis", grid: null, finish: null },
    { date: "2027-08-08", name: "San Diego", grid: null, finish: null },
    { date: "2027-08-15", name: "Off week", off: true, grid: null, finish: null },
    { date: "2027-08-21", name: "Bristol", grid: null, finish: null },
    { date: "2027-08-28", name: "WWTR", grid: null, finish: null },
    { date: "2027-09-04", name: "Daytona", grid: null, finish: null },
    { date: "2027-09-11", name: "Darlington", grid: null, finish: null },
    { date: "2027-09-18", name: "Richmond", chase: true, grid: null, finish: null },
    { date: "2027-09-25", name: "Watkins Glen", chase: true, grid: null, finish: null },
    { date: "2027-10-02", name: "New Hampshire", chase: true, grid: null, finish: null },
    { date: "2027-10-09", name: "Kansas", chase: true, grid: null, finish: null },
    { date: "2027-10-16", name: "Las Vegas", chase: true, grid: null, finish: null },
    { date: "2027-10-23", name: "Charlotte", chase: true, grid: null, finish: null },
    { date: "2027-10-30", name: "Phoenix", chase: true, grid: null, finish: null },
    { date: "2027-10-31", name: "Talladega", chase: true, grid: null, finish: null },
    { date: "2027-11-07", name: "Martinsville", chase: true, grid: null, finish: null },
    { date: "2027-11-20", name: "Homestead-Miami", chase: true, grid: null, finish: null },
  ],
  // Multi-day events shown on the home page countdown, the calendar file and the race-week banner.
  specials: [
    { date: "2027-06-02", end: "2027-06-06", name: "24 Hours of Le Mans", url: "lemans.html" }
  ]
};
