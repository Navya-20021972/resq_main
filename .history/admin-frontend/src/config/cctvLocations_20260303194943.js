// config/cctvLocations.js
// Campus locations with GPS coordinates and CCTV camera details

export const CAMPUS_LOCATIONS = {
  main_gate: {
    id: 'main_gate',
    name: 'Main Gate',
    lat: 10.0269,  // UPDATE THESE TO YOUR CAMPUS
    lng: 76.3265,
    cctvCameras: [
      { id: 'cctv_mg_1', name: 'Main Gate Entrance', type: 'entry' },
      { id: 'cctv_mg_2', name: 'Main Gate Exit', type: 'exit' }
    ]
  },
  canteen: {
    id: 'canteen',
    name: 'Canteen',
    lat: 9.528312666270441,
    lng: 76.82135118602386,
    cctvCameras: [
      { id: 'cctv_ct_1', name: 'Canteen Entrance', type: 'entry' },
      { id: 'cctv_ct_2', name: 'Canteen Dining', type: 'interior' },
      { id: 'cctv_ct_3', name: 'Canteen Exit', type: 'exit' }
    ]
  },
  cc: {
    id: 'cc',
    name: 'Central Complex (CC)',
    lat: 9.527767987721617,
    lng: 76.82158489327396,
    cctvCameras: [
      { id: 'cctv_cc_1', name: 'CC Main Entrance', type: 'entry' },
      { id: 'cctv_cc_2', name: 'CC Lab 1', type: 'interior' },
      { id: 'cctv_cc_3', name: 'CC Lab 2', type: 'interior' },
      { id: 'cctv_cc_4', name: 'CC Corridor', type: 'corridor' }
    ]
  },
  rb_lawn: {
    id: 'rb_lawn',
    name: 'RB Lawn',
    lat: 10.0285,
    lng: 76.3280,
    cctvCameras: [
      { id: 'cctv_rb_1', name: 'RB Lawn North', type: 'outdoor' },
      { id: 'cctv_rb_2', name: 'RB Lawn South', type: 'outdoor' }
    ]
  },
  library: {
    id: 'library',
    name: 'Library',
    lat: 10.0290,
    lng: 76.3285,
    cctvCameras: [
      { id: 'cctv_lb_1', name: 'Library Entrance', type: 'entry' },
      { id: 'cctv_lb_2', name: 'Library Reading Hall', type: 'interior' },
      { id: 'cctv_lb_3', name: 'Library Exit', type: 'exit' }
    ]
  },
  auditorium: {
    id: 'auditorium',
    name: 'Auditorium',
    lat: 10.0295,
    lng: 76.3290,
    cctvCameras: [
      { id: 'cctv_au_1', name: 'Auditorium Entrance', type: 'entry' },
      { id: 'cctv_au_2', name: 'Auditorium Stage', type: 'interior' }
    ]
  },
  sports_complex: {
    id: 'sports_complex',
    name: 'Sports Complex',
    lat: 10.0300,
    lng: 76.3295,
    cctvCameras: [
      { id: 'cctv_sp_1', name: 'Sports Complex Entrance', type: 'entry' },
      { id: 'cctv_sp_2', name: 'Sports Ground', type: 'outdoor' }
    ]
  },
  hostel_block_a: {
    id: 'hostel_block_a',
    name: 'Hostel Block A',
    lat: 10.0305,
    lng: 76.3300,
    cctvCameras: [
      { id: 'cctv_ha_1', name: 'Hostel A Main Gate', type: 'entry' },
      { id: 'cctv_ha_2', name: 'Hostel A Corridor', type: 'corridor' },
      { id: 'cctv_ha_3', name: 'Hostel A Common Room', type: 'interior' }
    ]
  },
  hostel_block_b: {
    id: 'hostel_block_b',
    name: 'Hostel Block B',
    lat: 10.0310,
    lng: 76.3305,
    cctvCameras: [
      { id: 'cctv_hb_1', name: 'Hostel B Main Gate', type: 'entry' },
      { id: 'cctv_hb_2', name: 'Hostel B Corridor', type: 'corridor' }
    ]
  },
  parking_area: {
    id: 'parking_area',
    name: 'Parking Area',
    lat: 10.0315,
    lng: 76.3310,
    cctvCameras: [
      { id: 'cctv_pk_1', name: 'Parking Entry', type: 'entry' },
      { id: 'cctv_pk_2', name: 'Parking Zone A', type: 'outdoor' },
      { id: 'cctv_pk_3', name: 'Parking Zone B', type: 'outdoor' },
      { id: 'cctv_pk_4', name: 'Parking Exit', type: 'exit' }
    ]
  }
};

export const CAMPUS_CENTER = { lat: 10.0285, lng: 76.3280, zoom: 15 };

export const getLocationById = (id) => CAMPUS_LOCATIONS[id] || null;

export const getAllLocations = () => Object.values(CAMPUS_LOCATIONS);

export const getCCTVsByLocation = (locationId) => {
  const location = CAMPUS_LOCATIONS[locationId];
  return location ? location.cctvCameras : [];
};

export default CAMPUS_LOCATIONS;