const multer = require('multer');
const path = require('path');
const fs = require('fs');

// Storage for student profile photos
const profileStorage = multer.diskStorage({
  destination: (req, file, cb) => {
    const dir = path.join(__dirname, '../uploads/profiles');
    fs.mkdirSync(dir, { recursive: true });
    cb(null, dir);
  },
  filename: (req, file, cb) => {
    const uniqueName = `profile_${Date.now()}_${Math.round(Math.random() * 1e9)}${path.extname(file.originalname)}`;
    cb(null, uniqueName);
  },
});

// Storage for face dataset images (sent from Python service or frontend)
const faceStorage = multer.diskStorage({
  destination: (req, file, cb) => {
    const studentId = req.params.studentNumId || req.params.studentId || req.body.studentId || req.body.studentNumId || 'unknown';
    const dir = path.join(__dirname, `../../ai-service/dataset/student_${studentId}`);
    fs.mkdirSync(dir, { recursive: true });
    cb(null, dir);
  },
  filename: (req, file, cb) => {
    const count = Date.now();
    cb(null, `face_${count}.jpg`);
  },
});

const imageFilter = (req, file, cb) => {
  if (file.mimetype.startsWith('image/')) {
    cb(null, true);
  } else {
    cb(new Error('Only image files are allowed!'), false);
  }
};

const uploadProfile = multer({
  storage: profileStorage,
  fileFilter: imageFilter,
  limits: { fileSize: 5 * 1024 * 1024 }, // 5MB
});

const uploadFace = multer({
  storage: faceStorage,
  fileFilter: imageFilter,
  limits: { fileSize: 2 * 1024 * 1024 }, // 2MB
});

module.exports = { uploadProfile, uploadFace };
