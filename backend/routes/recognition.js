const express = require('express');
const router = express.Router();
const { protect } = require('../middleware/auth');
const { uploadFace } = require('../middleware/upload');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const {
  captureFace,
  trainModel,
  recognizeFace,
  checkHealth,
  getDatasetStatus,
} = require('../controllers/recognitionController');

// Temp storage for recognition (face to recognize)
const tempStorage = multer.diskStorage({
  destination: (req, file, cb) => {
    const dir = path.join(__dirname, '../uploads/temp');
    fs.mkdirSync(dir, { recursive: true });
    cb(null, dir);
  },
  filename: (req, file, cb) => cb(null, `temp_${Date.now()}.jpg`),
});
const uploadTemp = multer({ storage: tempStorage });

router.get('/health', checkHealth);
router.get('/dataset-status', protect, getDatasetStatus);
router.post('/capture/:studentNumId', protect, uploadFace.single('face'), captureFace);
router.post('/train', protect, trainModel);
router.post('/recognize', protect, uploadTemp.single('image'), recognizeFace);

module.exports = router;
