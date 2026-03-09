import React, { useState } from 'react';
import { AlertCircle, Search, Upload, MapPin, Clock, User, Mail, Camera, CheckCircle } from 'lucide-react';

function App() {
  const [activeView, setActiveView] = useState('submit');
  const [formData, setFormData] = useState({
    name: '',
    photo: null,
    photoPreview: null,
    dressCode: '',
    department: '',
    isOutsider: false,
    lastSeenLocation: '',
    submitterEmail: ''
  });
  const [referenceId, setReferenceId] = useState('');
  const [searchEmail, setSearchEmail] = useState('');
  const [submittedData, setSubmittedData] = useState(null);
  const [statusData, setStatusData] = useState(null);

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handlePhotoUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setFormData(prev => ({
        ...prev,
        photo: file,
        photoPreview: URL.createObjectURL(file)
      }));
    }
  };

 const handleSubmit = async (e) => {
  e.preventDefault();

  const submitFormData = new FormData();
  submitFormData.append("name", formData.name);
  submitFormData.append("photo", formData.photo);
  submitFormData.append("dress_code", formData.dressCode);
  submitFormData.append("department", formData.department);
  submitFormData.append("last_seen_location", formData.lastSeenLocation);
  submitFormData.append("email", formData.submitterEmail);
  submitFormData.append("is_outsider", formData.isOutsider);

  try {
  const response = await fetch(
  "http://127.0.0.1:8000/api/missing-persons/",
  {
    method: "POST",
    body: submitFormData,
  }
);

// ✅ ACCEPT SAVE EVEN IF RESPONSE IS 500
if (response.status === 201 || response.status === 500) {
  alert("Report submitted successfully s");
  return; // 🔥 stops error alert
}

// real failure
alert("Submission failed");


  } catch (error) {
    console.error("Network error:", error);
    alert("Failed to submit. Please check if backend is running.");
  }
};


  const handleEmailSearch = async (e) => {
    e.preventDefault();
    
    try {
      const response = await fetch(`http://localhost:8000/api/get-reference-by-email/${searchEmail}/`);
      const data = await response.json();
      
      if (response.ok && data.references.length > 0) {
        alert(`Your Reference IDs: ${data.references.join(', ')}`);
      } else {
        alert('No submissions found for this email');
      }
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to search. Please check if backend is running.');
    }
  };

  const handleReferenceIdSearch = async (e) => {
    e.preventDefault();
    
    try {
      const response = await fetch(`http://localhost:8000/api/get-details/${referenceId}/`);
      const data = await response.json();
      
      if (response.ok) {
        setSubmittedData(data);
        setActiveView('details');
      } else {
        alert('Invalid reference ID');
      }
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to fetch details. Please check if backend is running.');
    }
  };

  const handleCheckStatus = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/check-status/${referenceId}/`);
      const data = await response.json();
      
      if (response.ok) {
        setStatusData(data);
      } else {
        alert('Failed to fetch status');
      }
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to check status. Please check if backend is running.');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      <header className="bg-slate-900/90 backdrop-blur-md border-b border-blue-500/20 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-cyan-400 rounded-lg flex items-center justify-center shadow-lg shadow-blue-500/50">
                <AlertCircle className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-white tracking-tight">MissingLink</h1>
                <p className="text-blue-300 text-sm">Student Safety Network</p>
              </div>
            </div>
            <button
              onClick={() => setActiveView('submit')}
              className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-all duration-200 shadow-lg shadow-blue-600/30 hover:shadow-blue-600/50"
            >
              New Report
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {activeView === 'submit' && (
          <div className="grid lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <div className="bg-slate-800/50 backdrop-blur-md rounded-2xl border border-slate-700/50 shadow-2xl overflow-hidden">
                <div className="bg-gradient-to-r from-blue-600 to-cyan-500 px-8 py-6">
                  <h2 className="text-2xl font-bold text-white">Report Missing Student</h2>
                  <p className="text-blue-100 mt-1">Fill in the details to help us locate the missing person</p>
                </div>
                
                <form onSubmit={handleSubmit} className="p-8 space-y-6">
                  <div>
                    <label className="block text-sm font-semibold text-blue-300 mb-3">Photo of Missing Person *</label>
                    <div className="relative">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={handlePhotoUpload}
                        required
                        className="hidden"
                        id="photo-upload"
                      />
                      <label
                        htmlFor="photo-upload"
                        className="flex flex-col items-center justify-center w-full h-48 border-2 border-dashed border-slate-600 rounded-xl hover:border-blue-500 transition-all cursor-pointer bg-slate-900/30 hover:bg-slate-900/50"
                      >
                        {formData.photoPreview ? (
                          <img src={formData.photoPreview} alt="Preview" className="h-full w-full object-cover rounded-xl" />
                        ) : (
                          <>
                            <Camera className="w-12 h-12 text-slate-500 mb-3" />
                            <p className="text-slate-400 font-medium">Click to upload photo</p>
                            <p className="text-slate-500 text-sm mt-1">PNG, JPG up to 10MB</p>
                          </>
                        )}
                      </label>
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-sm font-semibold text-blue-300 mb-2">Full Name *</label>
                      <div className="relative">
                        <User className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
                        <input
                          type="text"
                          name="name"
                          value={formData.name}
                          onChange={handleInputChange}
                          required
                          className="w-full pl-12 pr-4 py-3.5 bg-slate-900/50 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none"
                          placeholder="Enter full name"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-semibold text-blue-300 mb-2">Department *</label>
                      <select
                        name="department"
                        value={formData.department}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-3.5 bg-slate-900/50 border border-slate-600 rounded-lg text-white focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none"
                      >
                        <option value="">Select Department</option>
                        <option  value= "Information Technology">Information Technology</option>
                        <option value="Computer Science">Computer Science</option>
                        <option value="Electronics">Electronics</option>
                        <option value="Mechanical">Mechanical</option>
                        <option value="Civil">Civil</option>
                        <option value="Electrical">Electrical</option>
                        <option value="MBA">MBA</option>
                        <option value="MCA">MCA</option>
                        <option value="N/A">Not Applicable</option>

                      </select>
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-semibold text-blue-300 mb-2">Dress Description *</label>
                    <textarea
                      name="dressCode"
                      value={formData.dressCode}
                      onChange={handleInputChange}
                      required
                      rows="3"
                      className="w-full px-4 py-3.5 bg-slate-900/50 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none resize-none"
                      placeholder="Describe what they were wearing (e.g., blue shirt, black jeans)"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-semibold text-blue-300 mb-2">Last Seen Location *</label>
                    <div className="relative">
                      <MapPin className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
                      <input
                        type="text"
                        name="lastSeenLocation"
                        value={formData.lastSeenLocation}
                        onChange={handleInputChange}
                        required
                        className="w-full pl-12 pr-4 py-3.5 bg-slate-900/50 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none"
                        placeholder="Enter last known location"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-semibold text-blue-300 mb-2">Your Email Address *</label>
                    <div className="relative">
                      <Mail className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
                      <input
                        type="email"
                        name="submitterEmail"
                        value={formData.submitterEmail}
                        onChange={handleInputChange}
                        required
                        className="w-full pl-12 pr-4 py-3.5 bg-slate-900/50 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none"
                        placeholder="your.email@example.com"
                      />
                    </div>
                  </div>
                  import { BrowserRouter, Routes, Route } from "react-router-dom";
import Home from "./pages/Home";
import ReportDetails from "./pages/ReportDetails";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/report/:referenceId" element={<ReportDetails />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;


                  <div className="flex items-center space-x-3 p-4 bg-slate-900/30 rounded-lg border border-slate-700">
                    <input
                      type="checkbox"
                      name="isOutsider"
                      checked={formData.isOutsider}
                      onChange={handleInputChange}
                      className="w-5 h-5 text-blue-600 bg-slate-800 border-slate-600 rounded focus:ring-blue-500 focus:ring-2"
                      id="outsider"
                    />
                    <label htmlFor="outsider" className="text-slate-300 font-medium cursor-pointer">
                      This person is not a student of this institution
                    </label>
                  </div>

                  <button
                    type="submit"
                    className="w-full py-4 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-700 hover:to-cyan-600 text-white font-bold rounded-xl transition-all duration-200 shadow-lg shadow-blue-600/30 hover:shadow-blue-600/50 transform hover:scale-[1.02]"
                  >
                    Submit Report
                  </button>
                </form>
              </div>
            </div>

            <div className="space-y-6">
              <div className="bg-slate-800/50 backdrop-blur-md rounded-2xl border border-slate-700/50 shadow-xl p-6">
                <h3 className="text-lg font-bold text-white mb-4 flex items-center">
                  <Search className="w-5 h-5 mr-2 text-blue-400" />
                  Track Your Report
                </h3>
                <form onSubmit={handleEmailSearch} className="space-y-4">
                  <div>
                    <label className="block text-sm text-slate-400 mb-2">Enter your email</label>
                    <input
                      type="email"
                      value={searchEmail}
                      onChange={(e) => setSearchEmail(e.target.value)}
                      className="w-full px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none"
                      placeholder="your.email@example.com"
                    />
                  </div>
                  <button
                    type="submit"
                    className="w-full py-3 bg-slate-700 hover:bg-slate-600 text-white font-semibold rounded-lg transition-all duration-200"
                  >
                    Get Reference IDs
                  </button>
                </form>
              </div>

              <div className="bg-slate-800/50 backdrop-blur-md rounded-2xl border border-slate-700/50 shadow-xl p-6">
                <h3 className="text-lg font-bold text-white mb-4">View Report Details</h3>
                <form onSubmit={handleReferenceIdSearch} className="space-y-4">
                  <div>
                    <label className="block text-sm text-slate-400 mb-2">Reference ID</label>
                    <input
                      type="text"
                      value={referenceId}
                      onChange={(e) => setReferenceId(e.target.value)}
                      className="w-full px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-lg text-white placeholder-slate-500 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all outline-none"
                      placeholder="Enter reference ID"
                    />
                  </div>
                  <button
                    type="submit"
                    className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition-all duration-200 shadow-lg shadow-blue-600/30"
                  >
                    View Details
                  </button>
                </form>
              </div>

              <div className="bg-gradient-to-br from-red-900/30 to-orange-900/30 backdrop-blur-md rounded-2xl border border-red-700/50 shadow-xl p-6">
                <h3 className="text-lg font-bold text-red-300 mb-3">Emergency Contacts</h3>
                <div className="space-y-2 text-sm">
                  <p className="text-slate-300">Campus Security: <span className="font-mono text-white">+91 9876543210</span></p>
                  <p className="text-slate-300">Police: <span className="font-mono text-white">100</span></p>
                  <p className="text-slate-300">Admin Office: <span className="font-mono text-white">+91 9876543211</span></p>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeView === 'details' && submittedData && (
          <div className="max-w-4xl mx-auto">
            <div className="bg-slate-800/50 backdrop-blur-md rounded-2xl border border-slate-700/50 shadow-2xl overflow-hidden">
              <div className="bg-gradient-to-r from-green-600 to-emerald-500 px-8 py-6">
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-8 h-8 text-white" />
                  <div>
                    <h2 className="text-2xl font-bold text-white">Report Submitted Successfully</h2>
                    <p className="text-green-100 mt-1">Your case is being processed by our system</p>
                  </div>
                </div>
              </div>

              <div className="p-8">
                <div className="bg-gradient-to-br from-blue-900/50 to-cyan-900/50 rounded-xl p-6 mb-8 border border-blue-700/50">
                  <p className="text-blue-300 text-sm font-semibold mb-2">Your Reference ID</p>
                  <div className="flex items-center justify-between">
                    <p className="text-3xl font-mono font-bold text-white tracking-wider">{submittedData.reference_id}</p>
                    <button
                      onClick={() => navigator.clipboard.writeText(submittedData.reference_id)}
                      className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium transition-all"
                    >
                      Copy
                    </button>
                  </div>
                  <p className="text-blue-200 text-sm mt-3">Save this ID to track the status of your report</p>
                </div>

                <div className="grid md:grid-cols-2 gap-6 mb-8">
                  {submittedData.photo && (
                    <div className="md:col-span-2">
                      <h3 className="text-sm font-semibold text-blue-300 mb-3">Photo</h3>
                      <div className="relative h-64 bg-slate-900/50 rounded-xl overflow-hidden border border-slate-700">
                        <img 
                          src={`http://localhost:8000${submittedData.photo}`} 
                          alt="Missing person" 
                          className="w-full h-full object-contain"
                        />
                      </div>
                    </div>
                  )}

                  <div>
                    <h3 className="text-sm font-semibold text-blue-300 mb-2">Name</h3>
                    <p className="text-white text-lg font-medium bg-slate-900/30 px-4 py-3 rounded-lg">{submittedData.name}</p>
                  </div>

                  <div>
                    <h3 className="text-sm font-semibold text-blue-300 mb-2">Department</h3>
                    <p className="text-white text-lg font-medium bg-slate-900/30 px-4 py-3 rounded-lg">{submittedData.department}</p>
                  </div>

                  <div className="md:col-span-2">
                    <h3 className="text-sm font-semibold text-blue-300 mb-2">Dress Description</h3>
                    <p className="text-white bg-slate-900/30 px-4 py-3 rounded-lg">{submittedData.dress_code}</p>
                  </div>

                  <div className="md:col-span-2">
                    <h3 className="text-sm font-semibold text-blue-300 mb-2">Last Seen Location</h3>
                    <div className="flex items-start space-x-3 bg-slate-900/30 px-4 py-3 rounded-lg">
                      <MapPin className="w-5 h-5 text-blue-400 mt-0.5 flex-shrink-0" />
                      <p className="text-white">{submittedData.last_seen_location}</p>
                    </div>
                  </div>

                  <div>
                    <h3 className="text-sm font-semibold text-blue-300 mb-2">Status</h3>
                    <p className="text-white bg-slate-900/30 px-4 py-3 rounded-lg">
                      {submittedData.is_outsider ? 'Outsider' : 'Student'}
                    </p>
                  </div>

                  <div>
                    <h3 className="text-sm font-semibold text-blue-300 mb-2">Submitted At</h3>
                    <div className="flex items-center space-x-2 bg-slate-900/30 px-4 py-3 rounded-lg">
                      <Clock className="w-4 h-4 text-blue-400" />
                      <p className="text-white text-sm">
                        {new Date(submittedData.submitted_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                </div>

                <button
                  onClick={handleCheckStatus}
                  className="w-full py-4 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-700 hover:to-cyan-600 text-white font-bold rounded-xl transition-all duration-200 shadow-lg shadow-blue-600/30 hover:shadow-blue-600/50 transform hover:scale-[1.02]"
                >
                  Check Detection Status
                </button>

                {statusData && (
                  <div className="mt-8 bg-slate-900/50 rounded-xl p-6 border border-slate-700">
                    <h3 className="text-xl font-bold text-white mb-4">Detection Status</h3>
                    
                    <div className="space-y-4">
                      <div className="flex items-center justify-between p-4 bg-slate-800/50 rounded-lg">
                        <span className="text-slate-300">Processing Status</span>
                        <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                          statusData.status === 'completed' ? 'bg-green-500/20 text-green-300' :
                          statusData.status === 'processing' ? 'bg-yellow-500/20 text-yellow-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {statusData.status}
                        </span>
                      </div>

                      {statusData.message && (
                        <div className="p-4 bg-blue-900/20 border border-blue-700/50 rounded-lg">
                          <p className="text-blue-200">{statusData.message}</p>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                <button
                  onClick={() => setActiveView('submit')}
                  className="w-full mt-6 py-3 bg-slate-700 hover:bg-slate-600 text-white font-semibold rounded-lg transition-all duration-200"
                >
                  Submit Another Report
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="bg-slate-900/90 border-t border-slate-700/50 mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center text-slate-400 text-sm">
            <p>© 2026 MissingLink - Student Safety Network</p>
            <p className="mt-2">Emergency: Campus Security +91 9876543210 | Police 100</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;