import React, { useState, useEffect, useRef } from 'react';

import EmployeeLogin from './components/employee/EmployeeLogin';
import EmployeeDashboard from './components/employee/EmployeeDashboard';
import EmployeeRegister from './components/employee/EmployeeRegister';
import EmployeeForgotPassword from './components/employee/EmployeeForgotPassword';
import EmployeeOTPVerification from './components/employee/EmployeeOTPVerification';
import AdminForgotPassword from './components/admin/AdminForgotPassword';
import AdminOTPVerification from './components/admin/AdminOTPVerification';
import AdminLeaveManagement from './components/admin/AdminLeaveManagement';
import AdminMovementManagement from './components/admin/AdminMovementManagement';
import AdminSync from './components/admin/AdminSync';
import AdminNotice from './components/admin/AdminNotice';
import ResetPassword from './components/auth/ResetPassword';


// API BASE URL
const getHost = () => localStorage.getItem('backendHost') || '127.0.0.1';
const getPort = () => localStorage.getItem('backendPort') || '5000';
export const API_URL = `http://${getHost()}:${getPort()}`;

export default function App() {
  const [adminUser, setAdminUser] = useState(() => localStorage.getItem('adminUser') || null);
  const [employeeUser, setEmployeeUser] = useState(null);
  const [isEmployeePortal, setIsEmployeePortal] = useState(false);
  const [currentTab, setCurrentTab] = useState('dashboard');
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'light');

  const [employeeAuthView, setEmployeeAuthView] = useState('login'); // login, register, forgot_password, otp, reset_password
  const [adminAuthView, setAdminAuthView] = useState('login'); // login, forgot_password, otp, reset_password
  const [otpData, setOtpData] = useState(null);
  const [resetData, setResetData] = useState(null);

  useEffect(() => {
    document.body.classList.remove('theme-indigo', 'theme-green', 'theme-gray', 'theme-orange', 'theme-rose', 'theme-dark');
    if (theme !== 'light') {
      document.body.classList.add('theme-' + theme);
    }
    localStorage.setItem('theme', theme);
  }, [theme]);

  // Auth Form State
  const [isRegisterMode, setIsRegisterMode] = useState(false);
  const [loginUsername, setLoginUsername] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [loginError, setLoginError] = useState('');

  // Dashboard Stats State
  const [stats, setStats] = useState({ total_employees: 0, marked_today: 0, absent_today: 0 });
  const [recentRecords, setRecentRecords] = useState([]);

  // Attendance Records State
  const [records, setRecords] = useState([]);
  const [searchName, setSearchName] = useState('');
  const [searchId, setSearchId] = useState('');
  const [searchDate, setSearchDate] = useState('');

  // User Registration State
  const [regName, setRegName] = useState('');
  const [regId, setRegId] = useState('');
  const [regDept, setRegDept] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regPhone, setRegPhone] = useState('');
  const [regPhoto, setRegPhoto] = useState(null); // base64 string
  const regMsgTimeoutRef = useRef(null);
  const [regMsg, setRegMsg] = useState({ type: '', text: '' });
  const [showRegWebcam, setShowRegWebcam] = useState(false);

  const [employees, setEmployees] = useState([]);
  const [editingEmployee, setEditingEmployee] = useState(null);
  const [editPhoto, setEditPhoto] = useState(null);
  const [showEditWebcam, setShowEditWebcam] = useState(false);

  // Take Attendance State
  const [attendanceState, setAttendanceState] = useState({
    face_matched: false,
    employee_name: '',
    employee_id: '',
    face_confidence: 0,
    eye_status: 'Eyes Open',
    blink_count: 0,
    blink_verified: false,
    hand_detected: 'No',
    finger_count: 0,
    fingers_verified: false,
    already_marked: false,
    multiple_faces: false
  });
  const [showSuccessOverlay, setShowSuccessOverlay] = useState(false);
  const [successEmpName, setSuccessEmpName] = useState('');
  const [attendanceSessionId] = useState(() => 'sess_' + Math.random().toString(36).substring(2, 11));
  const [attendanceError, setAttendanceError] = useState('');
  const [isCameraZoomed, setIsCameraZoomed] = useState(false);

  // Reports State
  const [reportDate, setReportDate] = useState('');
  const [reportDept, setReportDept] = useState('');

  // Analytics State
  const [analyticsData, setAnalyticsData] = useState({
    weekly_trends: [],
    present_absent: [],
    department_distribution: []
  });

  // Settings tab state
  const [sysEntryHour, setSysEntryHour] = useState('09');
  const [sysEntryMinute, setSysEntryMinute] = useState('00');
  const [sysEntryAmPm, setSysEntryAmPm] = useState('AM');

  const [sysExitHour, setSysExitHour] = useState('05');
  const [sysExitMinute, setSysExitMinute] = useState('00');
  const [sysExitAmPm, setSysExitAmPm] = useState('PM');

  const [sysEmailsEnabled, setSysEmailsEnabled] = useState(false);
  const [emailLogs, setEmailLogs] = useState([]);
  const [sysSettingsMsg, setSysSettingsMsg] = useState({ type: '', text: '' });

  const [settingsHost, setSettingsHost] = useState(() => localStorage.getItem('backendHost') || '127.0.0.1');
  const [settingsPort, setSettingsPort] = useState(() => localStorage.getItem('backendPort') || '5000');
  const [serverSettingsMsg, setServerSettingsMsg] = useState({ type: '', text: '' });
  const [adminProfileUser, setAdminProfileUser] = useState('');
  const [adminProfilePassword, setAdminProfilePassword] = useState('');

  useEffect(() => {
    if (adminUser) {
      setAdminProfileUser(adminUser);
    }
  }, [adminUser]);

  // Webcam References
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const landmarkCanvasRef = useRef(null);
  const regVideoRef = useRef(null);
  const regCanvasRef = useRef(null);
  const fileInputRef = useRef(null);
  const editVideoRef = useRef(null);
  const editCanvasRef = useRef(null);
  const editFileInputRef = useRef(null);
  const processingTimerRef = useRef(null);
  const ttsAnnouncedRef = useRef(false);
  const warningActiveRef = useRef(false);
  const unrecognizedCounterRef = useRef(0);
  const successActiveRef = useRef(false);
  const popupActiveRef = useRef(false);
  const lessFingersCounterRef = useRef(0);
  const blinkFailedCounterRef = useRef(0);
  const lastFaceDetectedTimeRef = useRef(null);
  const multipleFacesAnnouncedRef = useRef(false);

  const [showWarningOverlay, setShowWarningOverlay] = useState(false);
  const [activePopup, setActivePopup] = useState(null);
  const [showVerificationCard, setShowVerificationCard] = useState(false);

  // Helper to show warning/error modals with voice announcements
  const showPopup = (type, title, message, voiceText) => {
    if (popupActiveRef.current || successActiveRef.current) return;

    popupActiveRef.current = true;
    warningActiveRef.current = true; // Block frame sender loop
    const id = Date.now();
    setActivePopup({ type, title, message, id });
    announceVoice(voiceText);

    setTimeout(() => {
      setActivePopup(current => {
        if (current && current.id === id) {
          popupActiveRef.current = false;
          warningActiveRef.current = false;
          return null;
        }
        return current;
      });
    }, 4000);
  };

  // Initialize Speech
  const announceVoice = (text) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      utterance.volume = 1.0;
      window._lastUtterance = utterance; // Prevent garbage collection bug
      window.speechSynthesis.speak(utterance);
    }
  };

  // Auth Handling
  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    const username = e.target.elements.username.value;
    const password = e.target.elements.password.value;
    try {
      const res = await fetch(`${API_URL}/api/admin/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });
      const data = await res.json();
      if (data.success) {
        setAdminUser(data.username);
        localStorage.setItem('adminUser', data.username);
      } else {
        setLoginError(data.message || 'Login failed');
      }
    } catch (err) {
      setLoginError('Could not connect to backend server.');
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoginError('');
    const username = e.target.elements.username.value;
    const password = e.target.elements.password.value;
    try {
      const res = await fetch(`${API_URL}/api/admin/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });
      const data = await res.json();
      if (data.success) {
        alert("Admin registered successfully! You can now log in.");
        setIsRegisterMode(false);
      } else {
        setLoginError(data.message || 'Registration failed');
      }
    } catch (err) {
      setLoginError('Could not connect to backend server.');
    }
  };

  const handleUpdateAdminProfile = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_URL}/api/admin/update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          current_username: adminUser,
          new_username: adminProfileUser,
          new_password: adminProfilePassword
        })
      });
      const data = await res.json();
      if (data.success) {
        alert("Admin profile updated successfully!");
        setAdminUser(adminProfileUser);
        localStorage.setItem('adminUser', adminProfileUser);
        setAdminProfilePassword('');
      } else {
        alert(data.message || "Failed to update admin profile.");
      }
    } catch (err) {
      alert("Failed to connect to backend server.");
    }
  };

  const handleLogout = () => {
    setAdminUser(null);
    localStorage.removeItem('adminUser');
    setCurrentTab('dashboard');
  };

  // Time Converters
  const parseTimeTo12h = (timeStr) => {
    if (!timeStr) return { h: '09', m: '00', ampm: 'AM' };
    const parts = timeStr.split(':');
    let h24 = parseInt(parts[0], 10);
    const m = parts[1] || '00';
    const ampm = h24 >= 12 ? 'PM' : 'AM';
    let h12 = h24 % 12;
    if (h12 === 0) h12 = 12;
    return { h: h12.toString().padStart(2, '0'), m: m, ampm: ampm };
  };

  const formatTimeTo24h = (h, m, ampm) => {
    let h24 = parseInt(h, 10);
    if (ampm === 'PM' && h24 < 12) h24 += 12;
    if (ampm === 'AM' && h24 === 12) h24 = 0;
    return `${h24.toString().padStart(2, '0')}:${m}:00`;
  };

  // System Settings Logic
  const fetchSysSettings = async () => {
    try {
      const res = await fetch(`${API_URL}/api/settings`);
      const data = await res.json();
      if (data.Entry_Time) {
        const { h, m, ampm } = parseTimeTo12h(data.Entry_Time);
        setSysEntryHour(h); setSysEntryMinute(m); setSysEntryAmPm(ampm);
      }
      if (data.Exit_Time) {
        const { h, m, ampm } = parseTimeTo12h(data.Exit_Time);
        setSysExitHour(h); setSysExitMinute(m); setSysExitAmPm(ampm);
      }
      setSysEmailsEnabled(data.Emails_Enabled === 1);

      const logsRes = await fetch(`${API_URL}/api/email-logs`);
      const logsData = await logsRes.json();
      if (Array.isArray(logsData)) setEmailLogs(logsData);
    } catch (err) {
      console.error("Failed to fetch settings", err);
    }
  };

  const saveSysSettings = async (e) => {
    e.preventDefault();
    setSysSettingsMsg({ type: '', text: '' });

    // Validation
    const entry24Str = formatTimeTo24h(sysEntryHour, sysEntryMinute, sysEntryAmPm);
    const exit24Str = formatTimeTo24h(sysExitHour, sysExitMinute, sysExitAmPm);

    const entryDate = new Date(`1970-01-01T${entry24Str}`);
    const exitDate = new Date(`1970-01-01T${exit24Str}`);

    if (exitDate <= entryDate) {
      setSysSettingsMsg({
        type: 'error',
        text: `❌ Invalid Schedule\n\nExit time must be greater than entry time.`
      });
      return;
    }

    try {
      const res = await fetch(`${API_URL}/api/settings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          Entry_Time: entry24Str,
          Exit_Time: exit24Str,
          Emails_Enabled: sysEmailsEnabled
        })
      });
      const data = await res.json();
      if (data.success) {
        setSysSettingsMsg({
          type: 'success',
          text: `✅ Schedule Saved Successfully\n\nEntry Time: ${sysEntryHour}:${sysEntryMinute} ${sysEntryAmPm}\nExit Time: ${sysExitHour}:${sysExitMinute} ${sysExitAmPm}\n\nEmail Notifications: ${sysEmailsEnabled ? 'Enabled' : 'Disabled'}`
        });
        fetchSysSettings();
        fetchDashboardStats();
      } else {
        setSysSettingsMsg({ type: 'error', text: `❌ Failed to save settings: ${data.message}` });
      }
    } catch (err) {
      setSysSettingsMsg({ type: 'error', text: "❌ Error saving settings." });
    }
  };

  const saveServerConfig = (e) => {
    e.preventDefault();
    localStorage.setItem('backendHost', settingsHost);
    localStorage.setItem('backendPort', settingsPort);
    setServerSettingsMsg({ type: 'success', text: '✅ Server configuration saved! Reloading application to apply changes...' });
    setTimeout(() => {
      window.location.reload();
    }, 1500);
  };

  // Fetch Dashboard Stats
  const fetchDashboardStats = async () => {
    try {
      const res = await fetch(`${API_URL}/api/admin/dashboard-stats`);
      const data = await res.json();
      setStats(data);

      // Also fetch recent records (first page of all records)
      const resRecords = await fetch(`${API_URL}/api/admin/records?limit=5`);
      const dataRecords = await resRecords.json();
      if (Array.isArray(dataRecords)) {
        setRecentRecords(dataRecords.slice(0, 5));
      } else {
        setRecentRecords([]);
      }
    } catch (err) {
      console.error("Stats fetching error", err);
    }
  };

  // Fetch Analytics
  const fetchAnalytics = async () => {
    try {
      const res = await fetch(`${API_URL}/api/admin/analytics`);
      const data = await res.json();
      setAnalyticsData(data);
    } catch (err) {
      console.error("Analytics fetching error", err);
    }
  };

  // Fetch Attendance Records
  const fetchRecords = async () => {
    try {
      const queryParams = new URLSearchParams({
        name: searchName,
        emp_id: searchId,
        date: searchDate
      });
      const res = await fetch(`${API_URL}/api/admin/records?${queryParams}`);
      const data = await res.json();
      if (Array.isArray(data)) {
        setRecords(data);
      } else {
        setRecords([]);
      }
    } catch (err) {
      console.error("Records query error", err);
    }
  };

  const fetchEmployees = async () => {
    try {
      const res = await fetch(`${API_URL}/api/users`);
      const data = await res.json();
      if (Array.isArray(data)) {
        setEmployees(data);
      }
    } catch (err) {
      console.error("Failed to fetch employees", err);
    }
  };

  useEffect(() => {
    if (adminUser) {
      if (currentTab === 'dashboard') fetchDashboardStats();
      if (currentTab === 'records') fetchRecords();
      if (currentTab === 'analytics') fetchAnalytics();
      if (currentTab === 'register_user') fetchEmployees();
      if (currentTab === 'settings') fetchSysSettings();
    }
  }, [adminUser, currentTab, searchName, searchId, searchDate]);

  // Start Camera Stream helper
  const startCamera = async (videoEl) => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 }
      });
      if (videoEl) {
        videoEl.srcObject = stream;
      }
    } catch (err) {
      console.error("Failed to access camera", err);
    }
  };

  const stopCamera = (videoEl) => {
    if (videoEl && videoEl.srcObject) {
      const tracks = videoEl.srcObject.getTracks();
      tracks.forEach(track => track.stop());
      videoEl.srcObject = null;
    }
  };

  // ----------------- TAKE ATTENDANCE EFFECT -----------------
  useEffect(() => {
    if (currentTab === 'take_attendance' && adminUser) {
      startCamera(videoRef.current);
      ttsAnnouncedRef.current = false;
      warningActiveRef.current = false;
      successActiveRef.current = false;
      unrecognizedCounterRef.current = 0;
      setAttendanceError('');
      // Setup continuous frame sender (~5 FPS)
      const sendFrameLoop = () => {
        if (!videoRef.current || !canvasRef.current) return;

        // Skip processing if a warning or success popup is currently shown
        if (successActiveRef.current || warningActiveRef.current) {
          processingTimerRef.current = setTimeout(sendFrameLoop, 200);
          return;
        }

        const video = videoRef.current;
        if (video.readyState < 2 || video.videoWidth === 0) {
          processingTimerRef.current = setTimeout(sendFrameLoop, 100);
          return;
        }

        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');

        // Draw frame onto canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        const dataUrl = canvas.toDataURL('image/jpeg', 0.7);

        fetch(`${API_URL}/api/attendance/process-frame`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ frame: dataUrl, session_id: attendanceSessionId })
        })
          .then(res => res.json())
          .then(data => {
            if (data.error) {
              setAttendanceError(data.error);
              if (data.error === "Office is closed" || data.error === "Office already closed") {
                showPopup('warning', 'Office is closed', 'Office is closed.', 'Office is closed.');
              }
              return;
            }
            setAttendanceState(data);

            if (data.multiple_faces) {
              if (!multipleFacesAnnouncedRef.current) {
                multipleFacesAnnouncedRef.current = true;
                announceVoice("Multiple faces detected. Please ensure only one person is visible.");
              }
            } else {
              if (!window.speechSynthesis || !window.speechSynthesis.speaking) {
                multipleFacesAnnouncedRef.current = false;
              }
            }

            // Manage auto-show/hide of the verification card
            if (data.face_detected) {
              lastFaceDetectedTimeRef.current = Date.now();
              setShowVerificationCard(true);
            } else {
              if (lastFaceDetectedTimeRef.current && Date.now() - lastFaceDetectedTimeRef.current > 2000) {
                lastFaceDetectedTimeRef.current = null;
                setShowVerificationCard(false);

                // Reset all verification states
                setAttendanceState({
                  face_detected: false,
                  face_matched: false,
                  employee_name: '',
                  employee_id: '',
                  face_confidence: 0,
                  eye_status: 'Eyes Open',
                  blink_count: 0,
                  blink_verified: false,
                  hand_detected: 'No',
                  finger_count: 0,
                  fingers_verified: false,
                  already_marked: false,
                  multiple_faces: false
                });

                // Reset backend session
                fetch(`${API_URL}/api/attendance/reset-session`, {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ session_id: attendanceSessionId })
                });
              }
            }

            // Clear and draw hand landmarks if available
            const lmCanvas = landmarkCanvasRef.current;
            if (lmCanvas) {
              const lmCtx = lmCanvas.getContext('2d');
              lmCtx.clearRect(0, 0, lmCanvas.width, lmCanvas.height);

              if (data.hand_landmarks && data.hand_landmarks.length > 0) {
                data.hand_landmarks.forEach(landmarks => {
                  const connections = [
                    [0, 1], [1, 2], [2, 3], [3, 4],
                    [0, 5], [5, 6], [6, 7], [7, 8],
                    [9, 10], [10, 11], [11, 12],
                    [13, 14], [14, 15], [15, 16],
                    [0, 17], [17, 18], [18, 19], [19, 20],
                    [5, 9], [9, 13], [13, 17]
                  ];

                  // Draw connections
                  lmCtx.strokeStyle = '#6366f1';
                  lmCtx.lineWidth = 3;
                  connections.forEach(([start, end]) => {
                    const pStart = landmarks[start];
                    const pEnd = landmarks[end];
                    if (pStart && pEnd) {
                      lmCtx.beginPath();
                      lmCtx.moveTo(pStart.x * lmCanvas.width, pStart.y * lmCanvas.height);
                      lmCtx.lineTo(pEnd.x * lmCanvas.width, pEnd.y * lmCanvas.height);
                      lmCtx.stroke();
                    }
                  });

                  // Draw joints
                  landmarks.forEach((lm, idx) => {
                    lmCtx.beginPath();
                    if ([4, 8, 12, 16, 20].includes(idx)) {
                      lmCtx.fillStyle = '#10b981';
                      lmCtx.arc(lm.x * lmCanvas.width, lm.y * lmCanvas.height, 6, 0, 2 * Math.PI);
                    } else {
                      lmCtx.fillStyle = '#f43f5e';
                      lmCtx.arc(lm.x * lmCanvas.width, lm.y * lmCanvas.height, 4, 0, 2 * Math.PI);
                    }
                    lmCtx.fill();
                  });
                });
              }
            }

            // Print logs in browser console
            if (data.face_detected) {
              console.log("[INFO] Face Detected");
              console.log(`[INFO] Face Match = ${data.face_confidence}%`);
            }
            if (data.hand_detected === "Yes") {
              console.log("[INFO] Hand Detected");
              console.log(`[INFO] Finger Count = ${data.finger_count}`);
            }
            if (data.blink_verified) {
              console.log("[INFO] Blink Verified");
            }

            // 1. Unrecognized Face Warning Voice
            if (data.face_detected && (!data.face_matched || data.face_confidence < 80) && !data.multiple_faces) {
              unrecognizedCounterRef.current += 1;
              if (unrecognizedCounterRef.current === 1) {
                announceVoice("Unknown person detected. Attendance rejected.");
              }
            } else {
              if (!window.speechSynthesis || !window.speechSynthesis.speaking) {
                unrecognizedCounterRef.current = 0;
              }
            }

            // 2. Already Marked Today Warning Popup
            if (data.face_matched && data.face_confidence >= 80 && data.already_marked && data.fingers_verified && !data.multiple_faces) {
              showPopup('warning', 'Attendance Already Recorded Today', '', 'Attendance already recorded today.');
              if (lmCanvas) {
                const lmCtx = lmCanvas.getContext('2d');
                lmCtx.clearRect(0, 0, lmCanvas.width, lmCanvas.height);
              }
              return;
            }

            // 3. Please Show All Five Fingers Error Popup
            if (data.face_matched && data.face_confidence >= 80 && !data.already_marked && data.hand_detected === 'Yes' && !data.fingers_verified && !data.multiple_faces) {
              lessFingersCounterRef.current += 1;
              if (lessFingersCounterRef.current >= 5) {
                lessFingersCounterRef.current = 0;
                showPopup('error', 'Please Show All Five Fingers', '', 'Please show all five fingers.');
                if (lmCanvas) {
                  const lmCtx = lmCanvas.getContext('2d');
                  lmCtx.clearRect(0, 0, lmCanvas.width, lmCanvas.height);
                }
                return;
              }
            } else {
              lessFingersCounterRef.current = 0;
            }

            // 4. Eye Blink Verification Failed Error Popup
            if (data.face_matched && data.face_confidence >= 80 && !data.already_marked && data.fingers_verified && !data.blink_verified && !data.multiple_faces) {
              blinkFailedCounterRef.current += 1;
              if (blinkFailedCounterRef.current >= 5) {
                blinkFailedCounterRef.current = 0;
                showPopup('error', 'Eye Blink Verification Failed', '', 'Eye blink verification failed.');
                if (lmCanvas) {
                  const lmCtx = lmCanvas.getContext('2d');
                  lmCtx.clearRect(0, 0, lmCanvas.width, lmCanvas.height);
                }
                return;
              }
            } else {
              blinkFailedCounterRef.current = 0;
            }

            // Trigger Attendance if conditions satisfied
            if (data.face_matched && data.face_confidence >= 80 && data.blink_verified && data.fingers_verified && !data.already_marked && !data.multiple_faces) {
              if (!ttsAnnouncedRef.current) {
                ttsAnnouncedRef.current = true;
                successActiveRef.current = true;

                // Call Record Attendance immediately
                fetch(`${API_URL}/api/attendance/record`, {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({
                    employee_id: data.employee_id,
                    name: data.employee_name,
                    frame: dataUrl
                  })
                })
                  .then(res => res.json())
                  .then(recordRes => {
                    if (recordRes.success) {
                      setSuccessEmpName(data.employee_name);
                      setShowSuccessOverlay(true);
                      announceVoice(`Attendance taken successfully. Welcome ${data.employee_name}`);

                      // Reset session on backend
                      fetch(`${API_URL}/api/attendance/reset-session`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ session_id: attendanceSessionId })
                      });

                      // Clear landmark canvas visually
                      if (lmCanvas) {
                        const lmCtx = lmCanvas.getContext('2d');
                        lmCtx.clearRect(0, 0, lmCanvas.width, lmCanvas.height);
                      }

                      setTimeout(() => {
                        setShowSuccessOverlay(false);
                        successActiveRef.current = false;
                        ttsAnnouncedRef.current = false;
                      }, 2500);
                    } else {
                      successActiveRef.current = false;
                      ttsAnnouncedRef.current = false;
                    }
                  })
                  .catch(() => {
                    successActiveRef.current = false;
                    ttsAnnouncedRef.current = false;
                  });
              }
            }
          })
          .catch(err => {
            console.error("Frame processing fetch error", err);
          })
          .finally(() => {
            processingTimerRef.current = setTimeout(sendFrameLoop, 200); // loop every 200ms
          });
      };

      // Delay loop start slightly to let camera initialize
      const startupTimer = setTimeout(sendFrameLoop, 1000);

      return () => {
        clearTimeout(startupTimer);
        clearTimeout(processingTimerRef.current);
        stopCamera(videoRef.current);
      };
    }
  }, [currentTab, adminUser]);

  // ----------------- REGISTRATION CAMERA -----------------
  useEffect(() => {
    if (showRegWebcam && regVideoRef.current) {
      startCamera(regVideoRef.current);
    }
    return () => {
      if (regVideoRef.current) stopCamera(regVideoRef.current);
    };
  }, [showRegWebcam]);

  // ----------------- EDIT CAMERA -----------------
  useEffect(() => {
    if (showEditWebcam && editVideoRef.current) {
      startCamera(editVideoRef.current);
    }
    return () => {
      if (editVideoRef.current) stopCamera(editVideoRef.current);
    };
  }, [showEditWebcam]);

  const snapRegPhoto = () => {
    if (regVideoRef.current && regCanvasRef.current) {
      const ctx = regCanvasRef.current.getContext('2d');
      ctx.drawImage(regVideoRef.current, 0, 0, 320, 240);
      const dataUrl = regCanvasRef.current.toDataURL('image/jpeg', 0.85);
      setRegPhoto(dataUrl);
      setShowRegWebcam(false);
      stopCamera(regVideoRef.current);
    }
  };

  const handleImageUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setRegPhoto(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleRegisterSubmit = async (e) => {
    e.preventDefault();
    if (regMsgTimeoutRef.current) clearTimeout(regMsgTimeoutRef.current);
    setRegMsg({ type: '', text: '' });
    if (!regPhoto) {
      setRegMsg({ type: 'error', text: 'Please capture or upload a profile photo.' });
      return;
    }

    const name = e.target.elements.regName.value;
    const empId = e.target.elements.regId.value;
    const dept = e.target.elements.regDept.value;
    const email = e.target.elements.regEmail.value;
    const phone = e.target.elements.regPhone.value;

    try {
      const res = await fetch(`${API_URL}/api/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          employee_id: empId,
          name: name,
          department: dept,
          email: email,
          phone: phone,
          photo: regPhoto
        })
      });
      const data = await res.json();
      if (data.success) {
        setRegMsg({ type: 'success', text: "✅ Employee Registered Successfully" });
        regMsgTimeoutRef.current = setTimeout(() => setRegMsg({ type: '', text: '' }), 3000);
        setRegName('');
        setRegId('');
        setRegDept('');
        setRegEmail('');
        setRegPhone('');
        setRegPhoto(null);
        fetchEmployees();
        fetchDashboardStats(); // refresh total count
      } else {
        setRegMsg({ type: 'error', text: data.message });
      }
    } catch (err) {
      setRegMsg({ type: 'error', text: 'Failed to connect to registration service.' });
    }
  };

  const handleUpdateEmployee = async (e) => {
    e.preventDefault();
    if (!editingEmployee) return;
    try {
      const res = await fetch(`${API_URL}/api/user/update/${editingEmployee.originalId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          employee_id: editingEmployee.Employee_ID,
          name: editingEmployee.Name,
          department: editingEmployee.Department,
          email: editingEmployee.Email,
          phone: editingEmployee.Phone_no,
          photo: editPhoto // optional new photo
        })
      });
      const data = await res.json();
      if (data.success) {
        alert("✅ Employee Updated Successfully");
        setEditingEmployee(null);
        setEditPhoto(null);
        fetchEmployees();
      } else {
        alert(data.message);
      }
    } catch (err) {
      alert("Failed to update employee.");
    }
  };

  const snapEditPhoto = () => {
    if (editVideoRef.current && editCanvasRef.current) {
      const ctx = editCanvasRef.current.getContext('2d');
      ctx.drawImage(editVideoRef.current, 0, 0, 320, 240);
      const dataUrl = editCanvasRef.current.toDataURL('image/jpeg', 0.85);
      setEditPhoto(dataUrl);
      setShowEditWebcam(false);
      stopCamera(editVideoRef.current);
    }
  };

  const handleEditImageUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => setEditPhoto(reader.result);
      reader.readAsDataURL(file);
    }
  };

  // Delete User Action
  const handleDeleteUser = async (empId, name) => {
    if (window.confirm(`Are you sure you want to delete ${name} (ID: ${empId})?`)) {
      try {
        const res = await fetch(`${API_URL}/api/user/delete/${empId}`, { method: 'DELETE' });
        const data = await res.json();
        if (data.success) {
          alert("✅ Employee Deleted Successfully");
          fetchRecords();
          fetchEmployees();
          fetchDashboardStats(); // refresh total count
        } else {
          alert(data.message);
        }
      } catch (err) {
        alert("Failed to delete user.");
      }
    }
  };

  // Reports Downloads
  const downloadReport = (format) => {
    const query = new URLSearchParams({
      format: format,
      date: reportDate,
      department: reportDept
    });
    window.open(`${API_URL}/api/reports/download?${query}`);
  };

  // Render Login Screens
  if (isEmployeePortal && !employeeUser) {
    if (employeeAuthView === 'register') {
      return (
        <EmployeeRegister
          onNavigateToLogin={() => setEmployeeAuthView('login')}
          onNavigateToOTP={(data) => {
            setOtpData(data);
            setEmployeeAuthView('otp');
          }}
        />
      );
    }
    if (employeeAuthView === 'forgot_password') {
      return (
        <EmployeeForgotPassword
          onNavigateToLogin={() => setEmployeeAuthView('login')}
          onNavigateToOTP={(data) => {
            setOtpData(data);
            setEmployeeAuthView('otp');
          }}
        />
      );
    }
    if (employeeAuthView === 'otp' && otpData) {
      return (
        <EmployeeOTPVerification
          otpData={otpData}
          onNavigateToLogin={() => setEmployeeAuthView('login')}
          onNavigateToResetPassword={(data) => {
            setResetData(data);
            setEmployeeAuthView('reset_password');
          }}
        />
      );
    }
    if (employeeAuthView === 'reset_password' && resetData) {
      return (
        <ResetPassword
          resetData={resetData}
          onNavigateToLogin={() => setEmployeeAuthView('login')}
        />
      );
    }
    return (
      <EmployeeLogin
        onLoginSuccess={(emp) => {
          setEmployeeUser(emp);
          setEmployeeAuthView('login');
        }}
        onNavigateToAdmin={() => {
          setIsEmployeePortal(false);
          setEmployeeAuthView('login');
        }}
        onNavigateToRegister={() => setEmployeeAuthView('register')}
        onNavigateToForgotPassword={() => setEmployeeAuthView('forgot_password')}
      />
    );
  }

  if (isEmployeePortal && employeeUser) {
    return <EmployeeDashboard employee={employeeUser} onLogout={() => setEmployeeUser(null)} />;
  }

  if (!adminUser) {
    if (adminAuthView === 'forgot_password') {
      return (
        <AdminForgotPassword
          onNavigateToLogin={() => setAdminAuthView('login')}
          onNavigateToOTP={(data) => {
            setOtpData(data);
            setAdminAuthView('otp');
          }}
        />
      );
    }
    if (adminAuthView === 'otp' && otpData) {
      return (
        <AdminOTPVerification
          otpData={otpData}
          onNavigateToLogin={() => setAdminAuthView('login')}
          onNavigateToResetPassword={(data) => {
            setResetData(data);
            setAdminAuthView('reset_password');
          }}
        />
      );
    }
    if (adminAuthView === 'reset_password' && resetData) {
      return (
        <ResetPassword
          resetData={resetData}
          onNavigateToLogin={() => setAdminAuthView('login')}
        />
      );
    }

    return (
      <div className="auth-container">
        <div className="glass-card auth-card">
          <form onSubmit={isRegisterMode ? handleRegister : handleLogin}>
            <div style={{ textAlign: 'center' }}>
              <div className="brand-logo" style={{ margin: '0 auto 16px' }}>
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" /></svg>
              </div>
              <h2 className="brand-name" style={{ fontSize: '1.5rem', display: 'block' }}>
                {isRegisterMode ? 'Admin Registration' : 'Smart Attendance'}
              </h2>
              {!isRegisterMode && (
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '4px' }}>
                  Administrative Portal Login
                </p>
              )}
            </div>

            {loginError && <div className="badge error" style={{ width: '100%', textAlign: 'center', padding: '8px' }}>{loginError}</div>}

            <div className="form-group">
              <label className="form-label">{isRegisterMode ? 'Email ID / Username' : 'Username'}</label>
              <input
                type="text"
                name="username"
                className="form-input"
                placeholder={isRegisterMode ? "e.g. admin@company.com" : "Enter admin username"}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Password</label>
              <input
                type="password"
                name="password"
                className="form-input"
                placeholder="Enter password"
                required
              />
            </div>

            {!isRegisterMode && (
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '5px', marginBottom: '10px' }}>
                <button
                  type="button"
                  style={{
                    background: 'none',
                    border: 'none',
                    color: 'var(--primary)',
                    cursor: 'pointer',
                    fontSize: '0.85rem',
                    fontWeight: 500,
                    textDecoration: 'underline',
                    padding: 0
                  }}
                  onClick={() => setAdminAuthView('forgot_password')}
                >
                  Forgot Password?
                </button>
              </div>
            )}

            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '8px' }}>
              {isRegisterMode ? 'Register Account' : 'Login'}
            </button>

            <div style={{ textAlign: 'center', marginTop: '4px' }}>
              <button
                type="button"
                className="btn btn-secondary"
                style={{ padding: '6px 12px', fontSize: '0.8rem', border: 'none', background: 'transparent', color: 'var(--primary)', fontWeight: 600, textDecoration: 'underline' }}
                onClick={() => {
                  setIsRegisterMode(!isRegisterMode);
                  setLoginError('');
                }}
              >
                {isRegisterMode ? 'Already have an account? Login here' : 'Need to register? Create an admin account'}
              </button>
            </div>


            <div style={{ marginTop: '20px', textAlign: 'center' }}>
              <button type="button" className="btn btn-secondary" onClick={() => setIsEmployeePortal(true)} style={{ width: '100%' }}>
                Employee Portal Login
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  }

  // Render Dashboard Layout
  return (
    <div className="app-container">
      {/* Sidebar menu */}
      <aside className="sidebar">
        <div className="brand-section">
          <div className="brand-logo">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" /></svg>
          </div>
          <h1 className="brand-name">Smart Attend</h1>
        </div>

        <ul className="menu-list">
          <li>
            <div className={`menu-item ${currentTab === 'dashboard' ? 'active' : ''}`} onClick={() => setCurrentTab('dashboard')}>
              <svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="9" rx="1" /><rect x="14" y="3" width="7" height="5" rx="1" /><rect x="14" y="12" width="7" height="9" rx="1" /><rect x="3" y="16" width="7" height="5" rx="1" /></svg>
              <span>Dashboard</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'take_attendance' ? 'active' : ''}`} onClick={() => setCurrentTab('take_attendance')}>
              <svg viewBox="0 0 24 24"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" /><circle cx="12" cy="13" r="4" /></svg>
              <span>Take Attendance</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'register_user' ? 'active' : ''}`} onClick={() => setCurrentTab('register_user')}>
              <svg viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="8.5" cy="7" r="4" /><line x1="20" y1="8" x2="20" y2="14" /><line x1="23" y1="11" x2="17" y2="11" /></svg>
              <span>Register User</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'records' ? 'active' : ''}`} onClick={() => setCurrentTab('records')}>
              <svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" /></svg>
              <span>Attendance Records</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'reports' ? 'active' : ''}`} onClick={() => setCurrentTab('reports')}>
              <svg viewBox="0 0 24 24"><path d="M21.2 15c.1-.7.1-1.4.1-2.1H12v9.3c.7 0 1.4-.1 2.1-.2l1-1.7a8.2 8.2 0 0 0 5-5.3z" /><path d="M12 2v10h10A10 10 0 1 0 12 2z" /></svg>
              <span>Reports</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'analytics' ? 'active' : ''}`} onClick={() => setCurrentTab('analytics')}>
              <svg viewBox="0 0 24 24"><line x1="18" y1="20" x2="18" y2="10" /><line x1="12" y1="20" x2="12" y2="4" /><line x1="6" y1="20" x2="6" y2="14" /></svg>
              <span>Analytics</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'leave_management' ? 'active' : ''}`} onClick={() => setCurrentTab('leave_management')}>
              <svg viewBox="0 0 24 24"><path d="M19 4h-3V2h-2v2h-4V2H8v2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H5V10h14v10zm0-12H5V6h14v2zm-7 5h5v5h-5z" /></svg>
              <span>Leave Management</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'office_movement' ? 'active' : ''}`} onClick={() => setCurrentTab('office_movement')}>
              <svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" /></svg>
              <span>Office Movement</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'settings' ? 'active' : ''}`} onClick={() => setCurrentTab('settings')}>
              <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" /></svg>
              <span>Settings</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'notices' ? 'active' : ''}`} onClick={() => setCurrentTab('notices')}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M11 5L6 9H2v6h4l5 4V5z" /><path d="M15.54 8.46a5 5 0 0 1 0 7.07" /><path d="M19.07 4.93a10 10 0 0 1 0 14.14" /></svg>
              <span>Broadcast Notice</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'sync' ? 'active' : ''}`} onClick={() => setCurrentTab('sync')}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z" /></svg>
              <span>Cloud Sync</span>
            </div>
          </li>


          <li className="sidebar-theme-selector" style={{ marginTop: 'auto', padding: '16px 8px 12px 8px', borderTop: '1px solid var(--border)' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
                <span>🎨</span> Theme Selector
              </div>
              <select
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
                className="form-input"
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  fontSize: '0.85rem',
                  borderRadius: '8px',
                  background: 'var(--card-bg)',
                  color: 'var(--text-primary)',
                  border: '1px solid var(--border)',
                  cursor: 'pointer'
                }}
              >
                <option value="light">Light Professional</option>
                <option value="indigo">Indigo Professional</option>
                <option value="green">Green Professional</option>
                <option value="gray">Gray Professional</option>
                <option value="orange">Sunset Orange</option>
                <option value="rose">Rose Red</option>
                <option value="dark">Dark Modern</option>
              </select>
            </div>
          </li>

          <li className="logout-btn" style={{ marginTop: 0, borderTop: 'none', paddingTop: 0 }}>
            <div className="menu-item" onClick={handleLogout}>
              <svg viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" y1="12" x2="9" y2="12" /></svg>
              <span>Logout</span>
            </div>
          </li>
        </ul>
      </aside>

      {/* Main content body */}
      <main className="main-content">

        {/* ----------------- 1. DASHBOARD TAB ----------------- */}
        {currentTab === 'dashboard' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Dashboard Overview</h2>
              <p className="page-subtitle">Welcome back, admin. Here are today's smart attendance stats.</p>
            </header>

            <section className="stats-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))' }}>
              <div className="glass-card stat-card">
                <div className="stat-info">
                  <h3>Entry Time</h3>
                  <p style={{ fontSize: '1.25rem' }}>
                    {stats.entry_time
                      ? `${parseTimeTo12h(stats.entry_time).h}:${parseTimeTo12h(stats.entry_time).m} ${parseTimeTo12h(stats.entry_time).ampm}`
                      : '09:00 AM'}
                  </p>
                </div>
                <div className="stat-icon primary">
                  <span>🌅</span>
                </div>
              </div>
              <div className="glass-card stat-card">
                <div className="stat-info">
                  <h3>Exit Time</h3>
                  <p style={{ fontSize: '1.25rem' }}>
                    {stats.exit_time
                      ? `${parseTimeTo12h(stats.exit_time).h}:${parseTimeTo12h(stats.exit_time).m} ${parseTimeTo12h(stats.exit_time).ampm}`
                      : '05:00 PM'}
                  </p>
                </div>
                <div className="stat-icon warning" style={{ background: 'rgba(245, 158, 11, 0.2)', color: 'var(--warning)' }}>
                  <span>🌇</span>
                </div>
              </div>
              <div className="glass-card stat-card">
                <div className="stat-info">
                  <h3>Total Employees</h3>
                  <p>{stats.total_employees}</p>
                </div>
                <div className="stat-icon secondary" style={{ background: 'rgba(16, 185, 129, 0.2)', color: 'var(--secondary)' }}>
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M23 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" /></svg>
                </div>
              </div>
              <div className="glass-card stat-card">
                <div className="stat-info">
                  <h3>Present Today</h3>
                  <p>{stats.marked_today}</p>
                </div>
                <div className="stat-icon success">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><polyline points="22 4 12 14.01 9 11.01" /></svg>
                </div>
              </div>
              <div className="glass-card stat-card">
                <div className="stat-info">
                  <h3>Absent Today</h3>
                  <p>{stats.absent_today}</p>
                </div>
                <div className="stat-icon accent">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10" /><line x1="15" y1="9" x2="9" y2="15" /><line x1="9" y1="9" x2="15" y2="15" /></svg>
                </div>
              </div>
            </section>

            <section className="glass-card">
              <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '20px' }}>Recent Attendance Activity</h3>
              <div className="table-container">
                {recentRecords.length === 0 ? (
                  <p style={{ textAlign: 'center', padding: '24px', color: 'var(--text-secondary)' }}>No attendance activities logged today.</p>
                ) : (
                  <table className="custom-table">
                    <thead>
                      <tr>
                        <th>Employee ID</th>
                        <th>Name</th>
                        <th>Date</th>
                        <th>Time</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {recentRecords.map(r => (
                        <tr key={r.ID}>
                          <td>{r.Employee_ID}</td>
                          <td style={{ fontWeight: 500 }}>{r.Name}</td>
                          <td>{r.Date}</td>
                          <td>{r.Time}</td>
                          <td><span className="badge success">{r.Status}</span></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </section>
          </div>
        )}

        {/* ----------------- 2. TAKE ATTENDANCE TAB ----------------- */}
        {currentTab === 'take_attendance' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Liveness Attendance Capture</h2>
              <p className="page-subtitle">Align employee face, verify eye blinks, and show five fingers.</p>
            </header>

            <div className={`attendance-layout ${isCameraZoomed ? 'camera-zoomed' : ''}`}>
              <div className="camera-container">
                {attendanceState.multiple_faces && (
                  <div style={{
                    width: '100%',
                    backgroundColor: 'rgba(239, 68, 68, 0.08)',
                    border: '2px solid var(--accent)',
                    borderRadius: '12px',
                    padding: '16px',
                    marginBottom: '16px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    textAlign: 'center',
                    boxShadow: 'var(--shadow-md)',
                    animation: 'scaleIn 0.3s ease-out'
                  }}>
                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      color: 'var(--accent)',
                      fontWeight: 800,
                      fontSize: '1.1rem',
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px',
                      marginBottom: '6px'
                    }}>
                      <span>⚠</span> MULTIPLE FACES DETECTED
                    </div>
                    <div style={{ color: 'var(--text-primary)', fontSize: '0.95rem', fontWeight: 600 }}>
                      Only One Person Allowed
                    </div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', fontWeight: 500, marginTop: '2px' }}>
                      Attendance Disabled
                    </div>
                  </div>
                )}
                {!attendanceState.multiple_faces && attendanceState.face_detected && (!attendanceState.face_matched || attendanceState.face_confidence < 80) && (
                  <div style={{
                    width: '100%',
                    backgroundColor: 'rgba(239, 68, 68, 0.08)',
                    border: '2px solid var(--accent)',
                    borderRadius: '12px',
                    padding: '16px',
                    marginBottom: '16px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    textAlign: 'center',
                    boxShadow: 'var(--shadow-md)',
                    animation: 'scaleIn 0.3s ease-out'
                  }}>
                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      color: 'var(--accent)',
                      fontWeight: 800,
                      fontSize: '1.1rem',
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px',
                      marginBottom: '6px'
                    }}>
                      <span>❌</span> UNKNOWN PERSON DETECTED
                    </div>
                    <div style={{ color: 'var(--text-primary)', fontSize: '0.95rem', fontWeight: 600 }}>
                      Face Not Recognized
                    </div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', fontWeight: 500, marginTop: '2px' }}>
                      Attendance Rejected
                    </div>
                  </div>
                )}
                <div className="camera-wrapper">
                  {/* Zoom Toggle Button */}
                  <button
                    type="button"
                    onClick={() => setIsCameraZoomed(!isCameraZoomed)}
                    style={{
                      position: 'absolute',
                      top: '16px',
                      left: '16px',
                      background: 'var(--card-bg)',
                      backdropFilter: 'blur(8px)',
                      border: '1px solid var(--border)',
                      padding: '8px',
                      borderRadius: '50%',
                      color: 'var(--text-primary)',
                      cursor: 'pointer',
                      zIndex: 6,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      boxShadow: 'var(--shadow-md)',
                      transition: 'all 0.2s ease',
                    }}
                    title={isCameraZoomed ? "Shrink Camera Screen" : "Zoom Camera Screen"}
                  >
                    {isCameraZoomed ? (
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M4 14h6v6M20 10h-6V4M14 10l7-7M10 14l-7 7" />
                      </svg>
                    ) : (
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" />
                      </svg>
                    )}
                  </button>
                  <video
                    ref={videoRef}
                    className="camera-video"
                    autoPlay
                    playsInline
                    muted
                  />
                  <canvas
                    ref={canvasRef}
                    width="640"
                    height="480"
                    style={{ display: 'none' }}
                  />
                  <canvas
                    ref={landmarkCanvasRef}
                    width="640"
                    height="480"
                    className="camera-canvas"
                  />
                  <div className="camera-overlay-scanning" />

                  {/* Floating Overlay Badge when no face is detected */}
                  {!showVerificationCard && (
                    <div style={{
                      position: 'absolute',
                      top: '16px',
                      left: '50%',
                      transform: 'translateX(-50%)',
                      background: 'var(--card-bg)',
                      backdropFilter: 'blur(8px)',
                      border: '1px solid var(--glass-border)',
                      padding: '8px 16px',
                      borderRadius: '20px',
                      color: 'var(--text-primary)',
                      fontWeight: 600,
                      fontSize: '0.85rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      zIndex: 5,
                      boxShadow: 'var(--shadow-md)',
                      animation: 'pulse 2s infinite'
                    }}>
                      <span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: 'var(--warning)' }} />
                      Waiting for person...
                    </div>
                  )}

                  {/* Attendance Success Banner */}
                  {showSuccessOverlay && (
                    <div style={{
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      width: '100%',
                      height: '100%',
                      background: 'rgba(16, 185, 129, 0.95)',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      zIndex: 10,
                      animation: 'fadeIn 0.3s ease-out'
                    }}>
                      <div style={{
                        width: '72px',
                        height: '72px',
                        borderRadius: '50%',
                        background: 'white',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        marginBottom: '16px',
                        boxShadow: '0 8px 24px rgba(0,0,0,0.2)'
                      }}>
                        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="4"><polyline points="20 6 9 17 4 12" /></svg>
                      </div>
                      <h2 style={{ fontSize: '1.8rem', fontWeight: 800, color: 'white', marginBottom: '8px' }}>Attendance Recorded!</h2>
                      <p style={{ fontSize: '1.25rem', color: '#ecfdf5', fontWeight: 500 }}>Welcome, {successEmpName}</p>
                    </div>
                  )}

                  {/* Multiple Faces Detected Blocker Overlay */}
                  {attendanceState.multiple_faces && (
                    <div style={{
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      width: '100%',
                      height: '100%',
                      background: 'rgba(239, 68, 68, 0.92)',
                      backdropFilter: 'blur(8px)',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      zIndex: 10,
                      animation: 'fadeIn 0.2s ease-out'
                    }}>
                      <div style={{
                        width: '72px',
                        height: '72px',
                        borderRadius: '50%',
                        background: 'white',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        marginBottom: '16px',
                        boxShadow: '0 8px 24px rgba(0,0,0,0.2)'
                      }}>
                        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#ef4444" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round">
                          <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                          <circle cx="9" cy="7" r="4" />
                          <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
                          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
                        </svg>
                      </div>
                      <h2 style={{ fontSize: '1.85rem', fontWeight: 800, color: 'white', marginBottom: '8px' }}>Multiple Faces Detected</h2>
                      <p style={{ fontSize: '1.25rem', color: '#fee2e2', fontWeight: 600 }}>Only one person allowed</p>
                    </div>
                  )}
                </div>

                {attendanceError && (
                  <div className="badge error" style={{ width: '100%', padding: '12px', borderRadius: '10px' }}>
                    {attendanceError}
                  </div>
                )}
              </div>

              {showVerificationCard ? (
                <div className="verification-card glass-card">
                  <h3 style={{ fontSize: '1.2rem', fontWeight: 600 }}>Verification Process</h3>

                  <div className="verification-status-panel">
                    <div className="status-row">
                      <span className="status-label">Employee ID</span>
                      <span style={{ fontWeight: 600 }}>{attendanceState.employee_id || '---'}</span>
                    </div>
                    <div className="status-row">
                      <span className="status-label">Name</span>
                      <span style={{ fontWeight: 600 }}>{attendanceState.employee_name || 'Scanning...'}</span>
                    </div>
                    <div className="status-row">
                      <span className="status-label">Face Match %</span>
                      <span style={{ fontWeight: 600, color: attendanceState.face_matched ? 'var(--secondary)' : 'var(--text-primary)' }}>
                        {attendanceState.face_confidence}%
                      </span>
                    </div>
                    <div className="status-row">
                      <span className="status-label">Eye Status</span>
                      <span className="badge warning" style={{
                        backgroundColor: attendanceState.eye_status === 'Blink Detected' ? 'rgba(16, 185, 129, 0.2)' :
                          attendanceState.eye_status === 'Eyes Closed' ? 'rgba(244, 63, 94, 0.2)' : 'rgba(99, 102, 241, 0.2)',
                        color: attendanceState.eye_status === 'Blink Detected' ? 'var(--secondary)' :
                          attendanceState.eye_status === 'Eyes Closed' ? 'var(--accent)' : 'var(--secondary)',
                        borderColor: 'transparent'
                      }}>{attendanceState.eye_status}</span>
                    </div>
                    <div className="status-row" style={{ flexDirection: 'column', alignItems: 'stretch', gap: '6px' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span className="status-label">Eye Blinks</span>
                        <span style={{ fontWeight: 600 }}>{attendanceState.blink_count} / 1</span>
                      </div>
                      <div style={{ width: '100%', height: '6px', background: 'rgba(255,255,255,0.05)', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{
                          height: '100%',
                          width: attendanceState.blink_verified ? '100%' : '0%',
                          background: 'var(--primary)',
                          transition: 'width 0.3s ease'
                        }} />
                      </div>
                    </div>
                    <div className="status-row">
                      <span className="status-label">Blink Verified</span>
                      <span style={{ fontWeight: 600 }}>{attendanceState.blink_verified ? '✅' : '❌'}</span>
                    </div>
                    <div className="status-row">
                      <span className="status-label">Finger Count</span>
                      <span style={{ fontWeight: 600 }}>{attendanceState.finger_count} / 5</span>
                    </div>
                  </div>

                  {/* Debug Information Panel */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', padding: '12px', background: 'var(--bg)', borderRadius: '10px', border: '1px solid var(--glass-border)' }}>
                    <h4 style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '2px' }}>Debug Information</h4>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px', fontSize: '0.82rem' }}>
                      <div>Face Detected: <span style={{ fontWeight: 600, color: attendanceState.face_detected ? 'var(--secondary)' : 'var(--text-secondary)' }}>{attendanceState.face_detected ? 'Yes' : 'No'}</span></div>
                      <div>Hand Detected: <span style={{ fontWeight: 600, color: attendanceState.hand_detected === 'Yes' ? 'var(--secondary)' : 'var(--text-secondary)' }}>{attendanceState.hand_detected || 'No'}</span></div>
                      <div>Finger Count: <span style={{ fontWeight: 600, color: attendanceState.fingers_verified ? 'var(--secondary)' : 'var(--text-primary)' }}>{attendanceState.finger_count}/5</span></div>
                      <div>Face Match: <span style={{ fontWeight: 600, color: attendanceState.face_matched ? 'var(--secondary)' : 'var(--text-primary)' }}>{attendanceState.face_confidence}%</span></div>
                      <div style={{ gridColumn: 'span 2' }}>Blink Count: <span style={{ fontWeight: 600, color: attendanceState.blink_verified ? 'var(--secondary)' : 'var(--text-primary)' }}>{attendanceState.blink_count}</span></div>
                    </div>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.5px', margin: 0 }}>Checklist</h4>
                      {attendanceState.finger_count === 5 && (
                        <span style={{ fontSize: '0.82rem', color: 'var(--secondary)', fontWeight: 600 }}>
                          ✅ Five Fingers Verified
                        </span>
                      )}
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 14px', background: 'var(--bg)', borderRadius: '10px', border: '1px solid var(--glass-border)' }}>
                      <span>1. Face Verified (&ge; 80%)</span>
                      <span className={`badge ${attendanceState.face_matched && attendanceState.face_confidence >= 80 ? 'success' : 'error'}`} style={{ fontWeight: 800 }}>
                        {attendanceState.face_matched && attendanceState.face_confidence >= 80 ? '✔' : '❌'}
                      </span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 14px', background: 'var(--bg)', borderRadius: '10px', border: '1px solid var(--glass-border)' }}>
                      <span>2. Eye Blink Verified</span>
                      <span className={`badge ${attendanceState.blink_verified ? 'success' : 'error'}`} style={{ fontWeight: 800 }}>
                        {attendanceState.blink_verified ? '✔' : '❌'}
                      </span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 14px', background: 'var(--bg)', borderRadius: '10px', border: '1px solid var(--glass-border)' }}>
                      <span>3. Five Finger Verification</span>
                      <span className={`badge ${attendanceState.fingers_verified ? 'success' : 'error'}`} style={{ fontWeight: 800 }}>
                        {attendanceState.fingers_verified ? '✔' : '❌'}
                      </span>
                    </div>
                  </div>

                  <div style={{ marginTop: 'auto', borderTop: '1px solid var(--glass-border)', paddingTop: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ fontSize: '0.95rem', fontWeight: 600 }}>Attendance Trigger:</span>
                      <span className="badge" style={{
                        background: attendanceState.already_marked ? 'rgba(245, 158, 11, 0.15)' :
                          (attendanceState.face_matched && attendanceState.face_confidence >= 80 && attendanceState.blink_verified && attendanceState.fingers_verified && !attendanceState.multiple_faces) ? 'rgba(16, 185, 129, 0.15)' : 'var(--bg)',
                        color: attendanceState.already_marked ? 'var(--warning)' :
                          (attendanceState.face_matched && attendanceState.face_confidence >= 80 && attendanceState.blink_verified && attendanceState.fingers_verified && !attendanceState.multiple_faces) ? 'var(--secondary)' : 'var(--text-secondary)',
                        border: !(attendanceState.face_matched && attendanceState.face_confidence >= 80 && attendanceState.blink_verified && attendanceState.fingers_verified && !attendanceState.multiple_faces) && !attendanceState.already_marked ? '1px solid var(--border)' : 'none'
                      }}>
                        {attendanceState.already_marked ? 'Already Marked' :
                          (attendanceState.face_matched && attendanceState.face_confidence >= 80 && attendanceState.blink_verified && attendanceState.fingers_verified && !attendanceState.multiple_faces) ? 'Activated' : 'Waiting'}
                      </span>
                    </div>

                    {/* Strict Conditions Blocking Banner */}
                    {!attendanceState.already_marked && !(attendanceState.face_matched && attendanceState.face_confidence >= 80 && attendanceState.blink_verified && attendanceState.fingers_verified && !attendanceState.multiple_faces) && (
                      <div style={{
                        backgroundColor: 'rgba(239, 68, 68, 0.08)',
                        border: '1px solid rgba(239, 68, 68, 0.2)',
                        padding: '12px',
                        borderRadius: '10px',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '6px',
                        fontSize: '0.82rem',
                        color: '#991B1B',
                        marginTop: '8px'
                      }}>
                        <div style={{ fontWeight: 600, color: '#B91C1C', marginBottom: '2px' }}>Blocked Conditions:</div>
                        {attendanceState.multiple_faces && (
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#B91C1C', fontWeight: 600 }}>
                            <span>❌ Multiple faces detected</span>
                          </div>
                        )}
                        {(!attendanceState.face_matched || attendanceState.face_confidence < 80) && !attendanceState.multiple_faces && (
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span>❌ Face not recognized or confidence &lt; 80%</span>
                          </div>
                        )}
                        {!attendanceState.fingers_verified && (
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span>❌ Please show all five fingers</span>
                          </div>
                        )}
                        {!attendanceState.blink_verified && (
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span>❌ Eye blink verification failed</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              ) : (
                <div className="verification-card glass-card" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '40px', minHeight: '360px' }}>
                  <div style={{ fontSize: '3rem', marginBottom: '20px', animation: 'pulse 2s infinite' }}>👤</div>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '8px', color: 'var(--text-primary)' }}>No Person Detected</h3>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.45 }}>Please stand in front of the camera</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ----------------- 3. REGISTER USER TAB ----------------- */}
        {currentTab === 'register_user' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Register Employee</h2>
              <p className="page-subtitle">Add new members to the employee dataset and rebuild face models.</p>
            </header>

            <div className="attendance-layout">
              <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <form onSubmit={handleRegisterSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                  <h3 style={{ fontSize: '1.2rem', fontWeight: 600 }}>Employee Details</h3>

                  {regMsg.text && (
                    <div className={`badge ${regMsg.type === 'success' ? 'success' : 'error'}`} style={{ padding: '10px', width: '100%', textAlign: 'center' }}>
                      {regMsg.text}
                    </div>
                  )}

                  <div className="form-grid">
                    <div className="form-group">
                      <label className="form-label">Full Name</label>
                      <input
                        type="text"
                        name="regName"
                        className="form-input"
                        placeholder="e.g. John Doe"
                        defaultValue={regName}
                        onChange={e => setRegName(e.target.value)}
                        required
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Employee ID</label>
                      <input
                        type="text"
                        name="regId"
                        className="form-input"
                        placeholder="e.g. EMP123"
                        defaultValue={regId}
                        onChange={e => setRegId(e.target.value)}
                        required
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Department</label>
                      <input
                        type="text"
                        name="regDept"
                        className="form-input"
                        placeholder="e.g. Engineering"
                        defaultValue={regDept}
                        onChange={e => setRegDept(e.target.value)}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label">Email</label>
                      <input
                        type="email"
                        name="regEmail"
                        className="form-input"
                        placeholder="e.g. john@company.com"
                        defaultValue={regEmail}
                        onChange={e => setRegEmail(e.target.value)}
                      />
                    </div>
                    <div className="form-group full-width">
                      <label className="form-label">Phone Number</label>
                      <input
                        type="tel"
                        name="regPhone"
                        className="form-input"
                        placeholder="e.g. +1 555-0199"
                        defaultValue={regPhone}
                        onChange={e => setRegPhone(e.target.value)}
                      />
                    </div>
                  </div>

                  <button type="submit" className="btn btn-primary" style={{ alignSelf: 'flex-start' }}>
                    Register Employee
                  </button>
                </form>
              </div>

              <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: '20px', alignItems: 'center' }}>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 600, width: '100%', textAlign: 'left' }}>Profile Photograph</h3>

                <div style={{
                  width: '100%',
                  aspectRatio: '4/3',
                  background: 'rgba(0,0,0,0.2)',
                  borderRadius: '12px',
                  border: '1px dashed var(--glass-border)',
                  overflow: 'hidden',
                  position: 'relative',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}>
                  {showRegWebcam ? (
                    <video ref={regVideoRef} autoPlay playsInline muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  ) : regPhoto ? (
                    <img src={regPhoto} alt="Profile preview" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  ) : (
                    <div style={{ color: 'var(--text-secondary)', textAlign: 'center', padding: '16px' }}>
                      <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" style={{ margin: '0 auto 12px' }}><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" /><circle cx="12" cy="13" r="4" /></svg>
                      No photo captured yet.
                    </div>
                  )}
                  <canvas ref={regCanvasRef} width="320" height="240" style={{ display: 'none' }} />
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', width: '100%' }}>
                  <div style={{ display: 'flex', gap: '12px', width: '100%' }}>
                    {showRegWebcam ? (
                      <button type="button" className="btn btn-primary" onClick={snapRegPhoto} style={{ flexGrow: 1 }}>
                        Capture Frame
                      </button>
                    ) : (
                      <>
                        <button type="button" className="btn btn-secondary" onClick={() => setShowRegWebcam(true)} style={{ flexGrow: 1 }}>
                          Open Camera
                        </button>
                        <button type="button" className="btn btn-secondary" onClick={() => fileInputRef.current?.click()} style={{ flexGrow: 1 }}>
                          Upload Image
                        </button>
                        <input
                          type="file"
                          ref={fileInputRef}
                          accept="image/*"
                          style={{ display: 'none' }}
                          onChange={handleImageUpload}
                        />
                      </>
                    )}
                  </div>

                  {regPhoto && (
                    <button type="button" className="btn btn-secondary" onClick={() => setRegPhoto(null)} style={{ width: '100%' }}>
                      Clear Photo
                    </button>
                  )}
                </div>
              </div>
            </div>

            {/* Registered Employees List */}
            <div className="glass-card" style={{ marginTop: '24px' }}>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '20px' }}>Registered Employees</h3>
              <div className="table-container">
                {employees.length === 0 ? (
                  <p style={{ textAlign: 'center', padding: '24px', color: 'var(--text-secondary)' }}>No employees registered yet.</p>
                ) : (
                  <table className="custom-table">
                    <thead>
                      <tr>
                        <th>Photo</th>
                        <th>Employee ID</th>
                        <th>Name</th>
                        <th>Department</th>
                        <th>Email</th>
                        <th>Phone</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {employees.map(emp => (
                        <tr key={emp.Employee_ID}>
                          <td>
                            <div style={{ width: '40px', height: '40px', borderRadius: '50%', overflow: 'hidden', background: 'var(--border)' }}>
                              <img src={`${API_URL}/api/photo?path=${encodeURIComponent(emp.Photo)}`} alt={emp.Name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} onError={(e) => { e.target.onerror = null; e.target.style.display = 'none'; e.target.parentElement.innerHTML = '👤'; e.target.parentElement.style.display = 'flex'; e.target.parentElement.style.alignItems = 'center'; e.target.parentElement.style.justifyContent = 'center'; }} />
                            </div>
                          </td>
                          <td>{emp.Employee_ID}</td>
                          <td style={{ fontWeight: 500 }}>{emp.Name}</td>
                          <td>{emp.Department || '-'}</td>
                          <td>{emp.Email || '-'}</td>
                          <td>{emp.Phone_no || '-'}</td>
                          <td>
                            <div style={{ display: 'flex', gap: '8px' }}>
                              <button
                                type="button"
                                className="btn btn-secondary"
                                style={{ padding: '4px 8px', fontSize: '0.8rem' }}
                                onClick={() => {
                                  setEditingEmployee({ ...emp, originalId: emp.Employee_ID });
                                  setEditPhoto(null);
                                }}
                              >
                                ✏️ Edit
                              </button>
                              <button
                                type="button"
                                className="btn btn-secondary"
                                style={{ padding: '4px 8px', fontSize: '0.8rem', color: '#ef4444', borderColor: 'rgba(239, 68, 68, 0.2)', backgroundColor: 'rgba(239, 68, 68, 0.05)' }}
                                onClick={() => handleDeleteUser(emp.Employee_ID, emp.Name)}
                              >
                                🗑️ Delete
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          </div>
        )}

        {/* ----------------- 4. ATTENDANCE RECORDS TAB ----------------- */}
        {currentTab === 'records' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Attendance Records & Users</h2>
              <p className="page-subtitle">Search registered employees and view historically logged attendance sheets.</p>
            </header>

            <section className="glass-card" style={{ marginBottom: '24px' }}>
              <div className="search-bar-row">
                <div className="search-input-wrapper">
                  <input
                    type="text"
                    className="form-input"
                    placeholder="Search by Employee Name..."
                    value={searchName}
                    onChange={e => setSearchName(e.target.value)}
                  />
                </div>
                <div className="search-input-wrapper">
                  <input
                    type="text"
                    className="form-input"
                    placeholder="Search by ID..."
                    value={searchId}
                    onChange={e => setSearchId(e.target.value)}
                  />
                </div>
                <div className="search-input-wrapper">
                  <input
                    type="date"
                    className="form-input"
                    value={searchDate}
                    onChange={e => setSearchDate(e.target.value)}
                  />
                </div>
              </div>

              <div className="table-container">
                {records.length === 0 ? (
                  <p style={{ textAlign: 'center', padding: '24px', color: 'var(--text-secondary)' }}>No records found matching filters.</p>
                ) : (
                  <table className="custom-table">
                    <thead>
                      <tr>
                        <th>Employee ID</th>
                        <th>Name</th>
                        <th>Date</th>
                        <th>Time</th>
                        <th>Status</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {records.map(r => (
                        <tr key={r.ID}>
                          <td>{r.Employee_ID}</td>
                          <td style={{ fontWeight: 500 }}>{r.Name}</td>
                          <td>{r.Date}</td>
                          <td>{r.Time}</td>
                          <td><span className="badge success">{r.Status}</span></td>
                          <td>
                            <button
                              className="btn btn-secondary"
                              style={{ padding: '6px 12px', fontSize: '0.8rem' }}
                              onClick={() => handleDeleteUser(r.Employee_ID, r.Name)}
                            >
                              Delete User
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </section>
          </div>
        )}

        {/* ----------------- 5. REPORTS TAB ----------------- */}
        {currentTab === 'reports' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Generate Reports</h2>
              <p className="page-subtitle">Download attendance database sheets filtered by date and departments.</p>
            </header>

            <section className="glass-card" style={{ maxWidth: '600px' }}>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                <div className="form-group">
                  <label className="form-label">Filter Date</label>
                  <input
                    type="date"
                    className="form-input"
                    value={reportDate}
                    onChange={e => setReportDate(e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Department</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. Engineering (Leave empty for all)"
                    value={reportDept}
                    onChange={e => setReportDept(e.target.value)}
                  />
                </div>

                <h4 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '12px' }}>Download Formats</h4>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
                  <button type="button" className="btn btn-secondary" onClick={() => downloadReport('csv')}>
                    CSV Spreadsheet
                  </button>
                  <button type="button" className="btn btn-secondary" onClick={() => downloadReport('excel')}>
                    Excel (XLSX)
                  </button>
                  <button type="button" className="btn btn-primary" onClick={() => downloadReport('pdf')}>
                    PDF Document
                  </button>
                </div>
              </div>
            </section>
          </div>
        )}

        {/* ----------------- 6. ANALYTICS TAB ----------------- */}
        {currentTab === 'analytics' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Data Analytics & Charts</h2>
              <p className="page-subtitle">Real-time charts depicting presence ratios, department distributions, and trends.</p>
            </header>

            <div className="stats-grid">
              {/* Present vs Absent Custom Donut Ring SVG */}
              <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <h3 style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>Present vs Absent Today</h3>
                <div style={{ position: 'relative', width: '180px', height: '180px' }}>
                  <svg width="180" height="180" viewBox="0 0 36 36" style={{ transform: 'rotate(-90deg)' }}>
                    <circle cx="18" cy="18" r="15.91" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="3" />
                    <circle
                      cx="18"
                      cy="18"
                      r="15.91"
                      fill="none"
                      stroke="var(--secondary)"
                      strokeWidth="3"
                      strokeDasharray={`${(stats.marked_today / (stats.total_employees || 1)) * 100} ${100 - ((stats.marked_today / (stats.total_employees || 1)) * 100)}`}
                      strokeDashoffset="0"
                    />
                  </svg>
                  <div style={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)',
                    textAlign: 'center'
                  }}>
                    <span style={{ fontSize: '1.6rem', fontWeight: 800 }}>
                      {stats.total_employees > 0 ? Math.round((stats.marked_today / stats.total_employees) * 100) : 0}%
                    </span>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Present Ratio</p>
                  </div>
                </div>
              </div>

              {/* Weekly Trends Custom SVG Bar Chart */}
              <div className="glass-card" style={{ gridColumn: 'span 2', display: 'flex', flexDirection: 'column' }}>
                <h3 style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>Weekly Attendance Trend (Last 7 Days)</h3>
                <div style={{ flexGrow: 1, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around', height: '140px', paddingBottom: '10px' }}>
                  {analyticsData.weekly_trends.length === 0 ? (
                    <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>No trend logs found.</span>
                  ) : (
                    analyticsData.weekly_trends.map((t, idx) => {
                      const barHeight = Math.max(10, Math.min(100, (t.present / (stats.total_employees || 1)) * 100));
                      return (
                        <div key={idx} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: '45px' }}>
                          <div style={{ fontSize: '0.8rem', fontWeight: 600, marginBottom: '6px' }}>{t.present}</div>
                          <div style={{
                            width: '24px',
                            height: `${barHeight}px`,
                            background: 'linear-gradient(to top, var(--primary), #818cf8)',
                            borderRadius: '6px 6px 0 0',
                            boxShadow: '0 0 10px var(--primary-glow)',
                            transition: 'height 0.4s ease'
                          }} />
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', marginTop: '8px' }}>
                            {t.date.substring(5)}
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            </div>

            {/* Department Attendance Distribution */}
            <section className="glass-card">
              <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '20px' }}>Department-wise Present Count</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                {analyticsData.department_distribution.length === 0 ? (
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>No department data registered.</p>
                ) : (
                  analyticsData.department_distribution.map((d, idx) => (
                    <div key={idx} style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.88rem' }}>
                        <span style={{ fontWeight: 500 }}>{d.department}</span>
                        <span style={{ color: 'var(--text-secondary)' }}>{d.count} present</span>
                      </div>
                      <div style={{ width: '100%', height: '8px', background: 'rgba(255,255,255,0.05)', borderRadius: '4px', overflow: 'hidden' }}>
                        <div style={{
                          height: '100%',
                          width: `${Math.min(100, (d.count / (stats.total_employees || 1)) * 100)}%`,
                          background: 'var(--secondary)',
                          borderRadius: '4px',
                          boxShadow: '0 0 8px var(--secondary-glow)'
                        }} />
                      </div>
                    </div>
                  ))
                )}
              </div>
            </section>
          </div>
        )}

        {/* ----------------- 6. LEAVE MANAGEMENT TAB ----------------- */}
        {currentTab === 'leave_management' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Leave Management</h2>
              <p className="page-subtitle">Review, approve, and reject employee leave requests.</p>
            </header>
            <AdminLeaveManagement />
          </div>
        )}

        {/* ----------------- 7. OFFICE MOVEMENT TAB ----------------- */}
        {currentTab === 'office_movement' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Office Movement Management</h2>
              <p className="page-subtitle">Track employees who are currently outside the office.</p>
            </header>
            <AdminMovementManagement />
          </div>
        )}

        {/* ----------------- 7. SETTINGS TAB ----------------- */}
        {currentTab === 'settings' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Portal Settings</h2>
              <p className="page-subtitle">Configure administrative configurations, network endpoints, and backup settings.</p>
            </header>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px', alignItems: 'start' }}>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                <section className="glass-card">
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>

                    {/* Attendance settings form */}
                    <form onSubmit={saveSysSettings}>
                      <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '16px' }}>Attendance & Notifications</h3>

                      {sysSettingsMsg && sysSettingsMsg.text && (
                        <div className={`badge ${sysSettingsMsg.type === 'success' ? 'success' : 'error'}`} style={{ marginBottom: '16px', padding: '12px', alignItems: 'flex-start', textAlign: 'left', whiteSpace: 'pre-wrap', lineHeight: '1.5' }}>
                          {sysSettingsMsg.text}
                        </div>
                      )}

                      <div className="form-grid" style={{ marginBottom: '16px' }}>
                        <div className="form-group">
                          <label className="form-label">Daily Entry Time</label>
                          <div style={{ display: 'flex', gap: '8px' }}>
                            <select className="form-input" value={sysEntryHour} onChange={e => setSysEntryHour(e.target.value)}>
                              {Array.from({ length: 12 }, (_, i) => (i + 1).toString().padStart(2, '0')).map(h => (
                                <option key={h} value={h}>{h}</option>
                              ))}
                            </select>
                            <span style={{ fontSize: '1.2rem', fontWeight: 600, alignSelf: 'center' }}>:</span>
                            <select className="form-input" value={sysEntryMinute} onChange={e => setSysEntryMinute(e.target.value)}>
                              {Array.from({ length: 60 }, (_, i) => i.toString().padStart(2, '0')).map(m => (
                                <option key={m} value={m}>{m}</option>
                              ))}
                            </select>
                            <select className="form-input" value={sysEntryAmPm} onChange={e => setSysEntryAmPm(e.target.value)}>
                              <option value="AM">AM</option>
                              <option value="PM">PM</option>
                            </select>
                          </div>
                        </div>

                        <div className="form-group">
                          <label className="form-label">Daily Exit Time (Absent trigger)</label>
                          <div style={{ display: 'flex', gap: '8px' }}>
                            <select className="form-input" value={sysExitHour} onChange={e => setSysExitHour(e.target.value)}>
                              {Array.from({ length: 12 }, (_, i) => (i + 1).toString().padStart(2, '0')).map(h => (
                                <option key={h} value={h}>{h}</option>
                              ))}
                            </select>
                            <span style={{ fontSize: '1.2rem', fontWeight: 600, alignSelf: 'center' }}>:</span>
                            <select className="form-input" value={sysExitMinute} onChange={e => setSysExitMinute(e.target.value)}>
                              {Array.from({ length: 60 }, (_, i) => i.toString().padStart(2, '0')).map(m => (
                                <option key={m} value={m}>{m}</option>
                              ))}
                            </select>
                            <select className="form-input" value={sysExitAmPm} onChange={e => setSysExitAmPm(e.target.value)}>
                              <option value="AM">AM</option>
                              <option value="PM">PM</option>
                            </select>
                          </div>
                        </div>
                      </div>

                      <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                        <input
                          type="checkbox"
                          id="emailToggle"
                          checked={sysEmailsEnabled}
                          onChange={e => setSysEmailsEnabled(e.target.checked)}
                          style={{ width: '18px', height: '18px', cursor: 'pointer' }}
                        />
                        <label htmlFor="emailToggle" style={{ fontSize: '0.95rem', cursor: 'pointer', userSelect: 'none' }}>
                          Enable Automatic Email Notifications (Present & Absent)
                        </label>
                      </div>
                      <button type="submit" className="btn btn-primary">Save Schedule</button>
                    </form>

                    {/* Show saved schedule below form */}
                    <div style={{ marginTop: '8px', padding: '16px', backgroundColor: 'var(--bg)', borderRadius: '10px', border: '1px solid var(--border)' }}>
                      <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '12px' }}>Current Schedule</h4>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.95rem' }}>
                        <div><span style={{ marginRight: '8px' }}>🕘</span> <strong>Entry Time:</strong> {sysEntryHour}:{sysEntryMinute} {sysEntryAmPm}</div>
                        <div><span style={{ marginRight: '8px' }}>🕔</span> <strong>Exit Time:</strong> {sysExitHour}:{sysExitMinute} {sysExitAmPm}</div>
                        <div><span style={{ marginRight: '8px' }}>📧</span> <strong>Email Notifications:</strong> {sysEmailsEnabled ? 'Enabled' : 'Disabled'}</div>
                      </div>
                    </div>

                    <div style={{ borderTop: '1px solid var(--glass-border)', paddingTop: '20px' }}>
                      <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '16px' }}>Backend Server Config</h3>

                      <form onSubmit={saveServerConfig}>
                        {serverSettingsMsg && serverSettingsMsg.text && (
                          <div className={`badge ${serverSettingsMsg.type === 'success' ? 'success' : 'error'}`} style={{ marginBottom: '16px', padding: '12px', whiteSpace: 'pre-wrap' }}>
                            {serverSettingsMsg.text}
                          </div>
                        )}
                        <div className="form-grid" style={{ marginBottom: '16px' }}>
                          <div className="form-group">
                            <label className="form-label">Server Host</label>
                            <input
                              type="text"
                              className="form-input"
                              value={settingsHost}
                              onChange={e => setSettingsHost(e.target.value)}
                              required
                            />
                          </div>
                          <div className="form-group">
                            <label className="form-label">Server Port</label>
                            <input
                              type="text"
                              className="form-input"
                              value={settingsPort}
                              onChange={e => setSettingsPort(e.target.value)}
                              required
                            />
                          </div>
                        </div>
                        <button type="submit" className="btn btn-primary" style={{ padding: '8px 16px', fontSize: '0.9rem' }}>Save Server Config</button>
                      </form>
                    </div>

                    <div style={{ borderTop: '1px solid var(--glass-border)', paddingTop: '20px' }}>
                      <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '16px' }}>Database Status</h3>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '12px', background: 'var(--bg)', borderRadius: '8px', border: '1px solid var(--glass-border)' }}>
                        <span>Active Connection:</span>
                        <span className="badge success">MySQL / SQLite Fallback Online</span>
                      </div>
                    </div>

                    <div style={{ borderTop: '1px solid var(--glass-border)', paddingTop: '20px' }}>
                      <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '16px' }}>🎨 Theme Selector</h3>
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(135px, 1fr))', gap: '12px' }}>
                        {[
                          { id: 'light', name: 'Light Professional', color: '#4F46E5', bg: '#F8FAFC' },
                          { id: 'indigo', name: 'Indigo Professional', color: '#6366F1', bg: '#EEF2FF' },
                          { id: 'green', name: 'Green Professional', color: '#16A34A', bg: '#F0FDF4' },
                          { id: 'gray', name: 'Gray Professional', color: '#475569', bg: '#F1F5F9' },
                          { id: 'orange', name: 'Sunset Orange', color: '#EA580C', bg: '#FFF7ED' },
                          { id: 'rose', name: 'Rose Red', color: '#E11D48', bg: '#FFF1F2' },
                          { id: 'dark', name: 'Dark Modern', color: '#818CF8', bg: '#0F172A' }
                        ].map((t) => (
                          <div
                            key={t.id}
                            onClick={() => setTheme(t.id)}
                            style={{
                              border: theme === t.id ? `2px solid ${t.color}` : '1px solid var(--border)',
                              borderRadius: '12px',
                              padding: '16px',
                              cursor: 'pointer',
                              background: t.bg,
                              display: 'flex',
                              flexDirection: 'column',
                              alignItems: 'center',
                              gap: '8px',
                              transition: 'all 0.2s ease',
                              boxShadow: theme === t.id ? 'var(--shadow-md)' : 'none'
                            }}
                          >
                            <div style={{ width: '24px', height: '24px', borderRadius: '50%', background: t.color, border: '2px solid white', boxShadow: '0 2px 4px rgba(0,0,0,0.1)' }} />
                            <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-primary)', textAlign: 'center' }}>
                              {t.name}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>

                  </div>
                </section>

                <section className="glass-card">
                  <form onSubmit={handleUpdateAdminProfile} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                    <h3 style={{ fontSize: '1.2rem', fontWeight: 600 }}>Administrative Credentials</h3>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '-12px' }}>
                      Update your active login email address or username and account password dynamically.
                    </p>

                    <div className="form-grid">
                      <div className="form-group">
                        <label className="form-label">Email ID / Username</label>
                        <input
                          type="text"
                          className="form-input"
                          value={adminProfileUser}
                          onChange={e => setAdminProfileUser(e.target.value)}
                          required
                        />
                      </div>
                      <div className="form-group">
                        <label className="form-label">New Password (leave blank to keep current)</label>
                        <input
                          type="password"
                          className="form-input"
                          placeholder="Enter new password"
                          value={adminProfilePassword}
                          onChange={e => setAdminProfilePassword(e.target.value)}
                        />
                      </div>
                    </div>

                    <button type="submit" className="btn btn-primary" style={{ alignSelf: 'flex-start' }}>
                      Update Credentials
                    </button>
                  </form>
                </section>
              </div>

              {/* Right Column: Email Logs */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', height: '100%' }}>
                <section className="glass-card" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                  <h3 style={{ fontSize: '1.2rem', fontWeight: 600, marginBottom: '16px' }}>Email Notification Logs</h3>
                  <div className="custom-scrollbar" style={{ flexGrow: 1, maxHeight: '800px', overflowY: 'auto' }}>
                    {emailLogs.length === 0 ? (
                      <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', textAlign: 'center', padding: '40px 0' }}>No email logs found.</p>
                    ) : (
                      <div className="table-responsive">
                        <table className="data-table">
                          <thead>
                            <tr>
                              <th>Date & Time</th>
                              <th>Employee</th>
                              <th>Type</th>
                              <th>Status</th>
                            </tr>
                          </thead>
                          <tbody>
                            {emailLogs.map((log) => (
                              <tr key={log.ID}>
                                <td style={{ fontSize: '0.85rem' }}>{log.Sent_At}</td>
                                <td style={{ fontWeight: 600 }}>{log.Employee_Name}</td>
                                <td>
                                  <span className={`badge ${log.Type === 'Present' ? 'success' : 'error'}`}>
                                    {log.Type}
                                  </span>
                                </td>
                                <td style={{ fontSize: '0.8rem', color: log.Status.includes('success') ? 'var(--secondary)' : 'var(--warning)' }}>
                                  {log.Status}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>
                </section>
              </div>

            </div>
          </div>
        )}

        {/* Notices & Announcements Tab */}
        {currentTab === 'notices' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Broadcast Announcements</h2>
              <p className="page-subtitle">Publish critical updates and official notices to all employee portals.</p>
            </header>
            <AdminNotice />
          </div>
        )}

        {/* Cloud Sync Tab */}
        {currentTab === 'sync' && (
          <div>
            <header className="page-header">
              <h2 className="page-title">Cloud Synchronization</h2>
              <p className="page-subtitle">Configure database synchronization and execute cloud sync commands.</p>
            </header>
            <AdminSync token={localStorage.getItem('adminToken') || 'admin'} />
          </div>
        )}
      </main>

      {/* Floating Centered Warning/Error Popup Modal */}
      {activePopup && (
        <div className="floating-popup-overlay">
          <div className={`floating-popup-card ${activePopup.type === 'error' ? 'popup-error' : 'popup-warning'}`}>
            <div className="popup-icon-container">
              <span className="popup-icon-text">
                {activePopup.type === 'error' ? '❌' : '⚠'}
              </span>
            </div>
            <h2 className="popup-title">{activePopup.title}</h2>
            {activePopup.message && (
              <p className="popup-message">{activePopup.message}</p>
            )}
          </div>
        </div>
      )}

      {/* Edit Employee Modal */}
      {editingEmployee && (
        <div className="floating-popup-overlay" style={{ zIndex: 1000, overflowY: 'auto', padding: '20px' }}>
          <div className="glass-card" style={{ maxWidth: '600px', width: '100%', margin: 'auto', position: 'relative' }}>
            <button
              type="button"
              onClick={() => { setEditingEmployee(null); setEditPhoto(null); setShowEditWebcam(false); }}
              style={{ position: 'absolute', top: '16px', right: '16px', background: 'transparent', border: 'none', color: 'var(--text-secondary)', cursor: 'pointer', fontSize: '1.2rem' }}
            >
              ✕
            </button>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 600, marginBottom: '20px' }}>Edit Employee</h2>
            <form onSubmit={handleUpdateEmployee}>
              <div className="form-grid" style={{ marginBottom: '20px' }}>
                <div className="form-group">
                  <label className="form-label">Full Name</label>
                  <input type="text" className="form-input" value={editingEmployee.Name} onChange={e => setEditingEmployee({ ...editingEmployee, Name: e.target.value })} required />
                </div>
                <div className="form-group">
                  <label className="form-label">Employee ID</label>
                  <input type="text" className="form-input" value={editingEmployee.Employee_ID} onChange={e => setEditingEmployee({ ...editingEmployee, Employee_ID: e.target.value })} required />
                </div>
                <div className="form-group">
                  <label className="form-label">Department</label>
                  <input type="text" className="form-input" value={editingEmployee.Department || ''} onChange={e => setEditingEmployee({ ...editingEmployee, Department: e.target.value })} />
                </div>
                <div className="form-group">
                  <label className="form-label">Email</label>
                  <input type="email" className="form-input" value={editingEmployee.Email || ''} onChange={e => setEditingEmployee({ ...editingEmployee, Email: e.target.value })} />
                </div>
                <div className="form-group full-width">
                  <label className="form-label">Phone Number</label>
                  <input type="tel" className="form-input" value={editingEmployee.Phone_no || ''} onChange={e => setEditingEmployee({ ...editingEmployee, Phone_no: e.target.value })} />
                </div>
              </div>

              <div style={{ marginBottom: '20px' }}>
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '12px' }}>Update Photograph (Optional)</h3>
                <div style={{ width: '100%', aspectRatio: '4/3', background: 'rgba(0,0,0,0.2)', borderRadius: '12px', overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '12px', border: '1px dashed var(--glass-border)', position: 'relative' }}>
                  {showEditWebcam ? (
                    <video ref={editVideoRef} autoPlay playsInline muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  ) : editPhoto ? (
                    <img src={editPhoto} alt="New photo" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  ) : (
                    <img src={`${API_URL}/api/photo?path=${encodeURIComponent(editingEmployee.Photo)}`} alt="Current photo" style={{ width: '100%', height: '100%', objectFit: 'cover' }} onError={(e) => { e.target.style.display = 'none'; e.target.parentElement.innerHTML = 'No photo available'; }} />
                  )}
                  <canvas ref={editCanvasRef} width="320" height="240" style={{ display: 'none' }} />
                </div>

                <div style={{ display: 'flex', gap: '12px', width: '100%' }}>
                  {showEditWebcam ? (
                    <button type="button" className="btn btn-primary" onClick={snapEditPhoto} style={{ flexGrow: 1 }}>Capture New Frame</button>
                  ) : (
                    <>
                      <button type="button" className="btn btn-secondary" onClick={() => setShowEditWebcam(true)} style={{ flexGrow: 1 }}>Open Camera</button>
                      <button type="button" className="btn btn-secondary" onClick={() => editFileInputRef.current?.click()} style={{ flexGrow: 1 }}>Upload Image</button>
                      <input type="file" ref={editFileInputRef} accept="image/*" style={{ display: 'none' }} onChange={handleEditImageUpload} />
                    </>
                  )}
                </div>
                {editPhoto && (
                  <button type="button" className="btn btn-secondary" onClick={() => setEditPhoto(null)} style={{ width: '100%', marginTop: '12px' }}>Clear New Photo</button>
                )}
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
                <button type="button" className="btn btn-secondary" onClick={() => { setEditingEmployee(null); setEditPhoto(null); setShowEditWebcam(false); }}>Cancel</button>
                <button type="submit" className="btn btn-primary">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
