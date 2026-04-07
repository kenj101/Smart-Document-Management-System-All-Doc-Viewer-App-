# React Native Android App Conversion Guide
## Smart Document Management, Analysis and Conversion System

---

## 📱 Overview

This guide explains how to convert the Flask web application into a **React Native Android app** while maintaining the same functionality. The approach involves:

1. **Backend**: Keep Flask API as-is (no changes needed)
2. **Frontend**: Replace HTML/CSS/JS with React Native components
3. **Platform**: Target Android (can also support iOS)

---

## 🏗️ System Architecture for React Native

```
┌─────────────────────────────────────────────────┐
│          REACT NATIVE ANDROID APP               │
│  ┌──────────────────────────────────────────┐   │
│  │  UI Components (React Native)            │   │
│  │  - Screens (Dashboard, Library, etc)     │   │
│  │  - Navigation Stack                      │   │
│  │  - Progress Indicators                   │   │
│  └──────────────────────────────────────────┘   │
│                      ↓                            │
│  ┌──────────────────────────────────────────┐   │
│  │  State Management (Redux/Context API)    │   │
│  │  - Documents store                       │   │
│  │  - Upload/Conversion progress            │   │
│  │  - Analytics tracking                    │   │
│  └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────┐
│   EXISTING FLASK BACKEND (NO CHANGES)           │
│   - /upload, /view, /convert, /analyze, etc     │
│   - Document processing                         │
│   - File management                             │
└─────────────────────────────────────────────────┘
```

---

## 🔧 Step-by-Step Conversion Process

### STEP 1: Project Setup

```bash
# Install Node.js and npm (if not already installed)
# https://nodejs.org/

# Create new React Native project
npx react-native init SmartDocSystem

# Navigate to project
cd SmartDocSystem

# Install additional dependencies
npm install @react-navigation/native @react-navigation/bottom-tabs @react-navigation/stack
npm install react-native-screens react-native-safe-area-context
npm install axios redux react-redux redux-thunk
npm install react-native-document-picker
npm install react-native-fs
npm install react-native-progress
npm install react-native-linear-gradient
```

### STEP 2: Project Structure

```
SmartDocSystem/
├── android/                    # Android-specific code
├── ios/                        # iOS-specific code (optional)
├── src/
│   ├── screens/
│   │   ├── DashboardScreen.js
│   │   ├── LibraryScreen.js
│   │   ├── ViewerScreen.js
│   │   ├── ConvertScreen.js
│   │   └── SearchScreen.js
│   ├── components/
│   │   ├── DocumentCard.js
│   │   ├── ProgressBar.js
│   │   ├── StatusMessage.js
│   │   └── StatCard.js
│   ├── navigation/
│   │   └── Navigation.js
│   ├── redux/
│   │   ├── actions/
│   │   │   ├── documentActions.js
│   │   │   ├── uploadActions.js
│   │   │   └── conversionActions.js
│   │   ├── reducers/
│   │   │   ├── documentReducer.js
│   │   │   ├── uploadReducer.js
│   │   │   └── conversionReducer.js
│   │   └── store.js
│   ├── services/
│   │   ├── apiService.js       # API calls to Flask backend
│   │   └── fileService.js      # File handling
│   ├── styles/
│   │   └── theme.js            # Colors, fonts (Poppins)
│   └── App.js                  # Root component
├── app.json                     # App configuration
├── package.json
└── .env                         # Backend API URL
```

---

## 🎨 Key UI Screens to Create

### 1. **Dashboard Screen** (Home Tab)
- Display statistics: Total docs, Conversions, Searches
- Recent documents grid
- Quick action buttons
- Recent activity feed

```jsx
// Example
<View style={styles.container}>
  <Text style={styles.title}>Dashboard</Text>
  
  {/* Statistics */}
  <ScrollView horizontal>
    <StatCard title="Total Docs" value={documents.length} />
    <StatCard title="Conversions" value={conversions} />
    <StatCard title="Searches" value={searches} />
  </ScrollView>
  
  {/* Recent Documents */}
  <FlatList
    data={recentDocs}
    renderItem={({item}) => <DocumentCard doc={item} />}
  />
</View>
```

### 2. **Library Screen** (My Documents Tab)
- Grid view of all documents
- Filters: File type, Date, Tags
- Search functionality
- Download/delete options

### 3. **Viewer Screen** (Document View)
- Document content display
- Text extraction preview
- Analysis panel (Summary, Keywords, Metadata)
- Download button

### 4. **Convert Screen** (Format Conversion)
- Source document selector
- Target format chips (DOCX, TXT, HTML, MD)
- Progress indicator during conversion
- Conversion history

### 5. **Search Screen** (Search Results)
- Full-text search with keywords
- Result cards with snippets
- Quick view/download

---

## 📡 API Service Layer

Create `src/services/apiService.js`:

```javascript
import axios from 'axios';
import { API_BASE_URL } from '@env';

const API_URL = API_BASE_URL || 'http://192.168.1.100:5000'; // Update with your backend URL

export const apiService = {
  // Get all documents
  async getDocuments() {
    try {
      const response = await axios.get(`${API_URL}/documents`);
      return response.data;
    } catch (error) {
      throw new Error('Failed to fetch documents: ' + error.message);
    }
  },

  // Upload document with progress
  async uploadDocument(file, onProgress) {
    const formData = new FormData();
    formData.append('file', {
      uri: file.uri,
      type: file.type,
      name: file.name,
    });

    try {
      const response = await axios.post(`${API_URL}/upload`, formData, {
        onUploadProgress: (progressEvent) => {
          const percentComplete = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          onProgress && onProgress(percentComplete);
        },
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      return response.data;
    } catch (error) {
      throw new Error('Upload failed: ' + error.message);
    }
  },

  // View document
  async viewDocument(docId) {
    try {
      const response = await axios.get(`${API_URL}/view/${docId}`);
      return response.data;
    } catch (error) {
      throw new Error('Failed to view document: ' + error.message);
    }
  },

  // Analyze document
  async analyzeDocument(docId) {
    try {
      const response = await axios.get(`${API_URL}/analyze/${docId}`);
      return response.data;
    } catch (error) {
      throw new Error('Failed to analyze document: ' + error.message);
    }
  },

  // Convert document
  async convertDocument(docId, targetFormat, onProgress) {
    try {
      // Simulate progress since backend doesn't stream
      const progressInterval = setInterval(() => {
        onProgress && onProgress(Math.min(90, Math.random() * 100));
      }, 300);

      const response = await axios.post(`${API_URL}/convert/${docId}`, {
        target_format: targetFormat,
      });

      clearInterval(progressInterval);
      onProgress && onProgress(100);
      return response.data;
    } catch (error) {
      throw new Error('Conversion failed: ' + error.message);
    }
  },

  // Search documents
  async searchDocuments(query) {
    try {
      const response = await axios.get(`${API_URL}/search?q=${encodeURIComponent(query)}`);
      return response.data;
    } catch (error) {
      throw new Error('Search failed: ' + error.message);
    }
  },

  // Download document
  downloadDocument(docId, fileName) {
    return `${API_URL}/download/${docId}`;
  },
};
```

---

## 🎯 Redux State Management

### Document Actions (`src/redux/actions/documentActions.js`):

```javascript
export const FETCH_DOCUMENTS = 'FETCH_DOCUMENTS';
export const FETCH_DOCUMENTS_SUCCESS = 'FETCH_DOCUMENTS_SUCCESS';
export const FETCH_DOCUMENTS_FAILURE = 'FETCH_DOCUMENTS_FAILURE';

export const fetchDocuments = () => (dispatch) => {
  dispatch({ type: FETCH_DOCUMENTS });
  apiService.getDocuments()
    .then(data => {
      dispatch({ type: FETCH_DOCUMENTS_SUCCESS, payload: data });
    })
    .catch(error => {
      dispatch({ type: FETCH_DOCUMENTS_FAILURE, payload: error.message });
    });
};
```

### Upload Actions with Progress:

```javascript
export const UPLOAD_START = 'UPLOAD_START';
export const UPLOAD_PROGRESS = 'UPLOAD_PROGRESS';
export const UPLOAD_SUCCESS = 'UPLOAD_SUCCESS';
export const UPLOAD_FAILURE = 'UPLOAD_FAILURE';

export const uploadDocument = (file) => (dispatch) => {
  dispatch({ type: UPLOAD_START });
  
  apiService.uploadDocument(file, (progress) => {
    dispatch({ type: UPLOAD_PROGRESS, payload: progress });
  })
    .then(data => {
      dispatch({ type: UPLOAD_SUCCESS, payload: data.doc });
    })
    .catch(error => {
      dispatch({ type: UPLOAD_FAILURE, payload: error.message });
    });
};
```

---

## 🔌 Backend Configuration

### Setup Backend for Mobile App

Edit `app.py` to allow CORS and mobile connections:

```python
# app.py
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS

# Allow both 127.0.0.1 and your network IP
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)  # Accessible from mobile
```

### Network Setup

1. **Get your computer's IP address:**
   - Windows: Run `ipconfig` in terminal, look for "IPv4 Address" (e.g., `192.168.1.100`)
   - Mac/Linux: Run `ifconfig`, look for "inet" address

2. **Update `.env` file:**
   ```
   API_BASE_URL=http://192.168.1.100:5000
   ```

3. **Ensure mobile device is on same network as backend**

---

## 📦 Key React Native Dependencies

| Package | Purpose |
|---------|---------|
| `@react-navigation/native` | Navigation between screens |
| `@react-navigation/bottom-tabs` | Tab navigation |
| `@react-navigation/stack` | Stack navigation |
| `axios` | HTTP requests to Flask API |
| `redux` | State management |
| `react-redux` | Redux integration |
| `react-native-document-picker` | File selection |
| `react-native-fs` | File system access |
| `react-native-progress` | Progress bars |
| `react-native-linear-gradient` | Gradient backgrounds (Poppins theme) |

---

## 🎨 Styling with React Native

Use Poppins font and maintain consistency:

```javascript
// src/styles/theme.js
export const colors = {
  bg: '#F7F6F3',
  surface: '#FFFFFF',
  border: '#E5E3DD',
  text1: '#1C1B19',
  text2: '#5C5A54',
  text3: '#9C9A92',
  accent: '#2D5BE3',
  accentSoft: '#EBF0FD',
  success: '#1A7A4A',
  error: '#C0392B',
};

export const fonts = {
  poppins: 'Poppins',
  sizes: {
    xxl: 24,
    xl: 18,
    lg: 16,
    md: 14,
    sm: 12,
    xs: 10,
  },
};

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.bg,
    paddingHorizontal: 16,
  },
  card: {
    backgroundColor: colors.surface,
    borderRadius: 12,
    padding: 14,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: colors.border,
  },
  button: {
    backgroundColor: colors.accent,
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  buttonText: {
    color: '#fff',
    fontFamily: fonts.poppins,
    fontSize: fonts.sizes.md,
    fontWeight: '600',
  },
});
```

---

## 🚀 Building & Deployment

### Build APK for Android

```bash
# Generate signing key (one-time)
keytool -genkey -v -keystore my-release-key.jks -keyalg RSA -keysize 2048 -validity 10000 -alias my-key-alias

# Build APK
cd android
./gradlew assembleRelease

# APK location: android/app/build/outputs/apk/release/app-release.apk
```

### Install on Android Device

```bash
# Connect device via USB
npm run android

# Or manually
adb install android/app/build/outputs/apk/release/app-release.apk
```

---

## 📝 Example Component: Document Card

```jsx
// src/components/DocumentCard.js
import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { colors, fonts } from '../styles/theme';

export const DocumentCard = ({ doc, onPress, onDownload }) => {
  const getFileIcon = (type) => {
    const icons = { pdf: '📄', docx: '📝', txt: '📋', xlsx: '📊' };
    return icons[type] || '📃';
  };

  return (
    <TouchableOpacity style={styles.card} onPress={onPress}>
      <View style={styles.header}>
        <Text style={styles.icon}>{getFileIcon(doc.file_type)}</Text>
        <View style={styles.info}>
          <Text style={styles.name} numberOfLines={1}>{doc.filename}</Text>
          <Text style={styles.size}>{(doc.file_size / 1024 / 1024).toFixed(2)} MB</Text>
        </View>
        <TouchableOpacity onPress={() => onDownload && onDownload(doc.id)}>
          <Text style={styles.download}>⬇️</Text>
        </TouchableOpacity>
      </View>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: 10,
    padding: 14,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: colors.border,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
  },
  icon: {
    fontSize: 28,
  },
  info: {
    flex: 1,
  },
  name: {
    fontFamily: fonts.poppins,
    fontSize: fonts.sizes.md,
    fontWeight: '500',
    color: colors.text1,
  },
  size: {
    fontFamily: fonts.poppins,
    fontSize: fonts.sizes.xs,
    color: colors.text3,
    marginTop: 2,
  },
  download: {
    fontSize: 16,
  },
});
```

---

## ✅ Migration Checklist

- [ ] Set up React Native project
- [ ] Install all dependencies
- [ ] Create project folder structure
- [ ] Implement all screen components
- [ ] Set up Redux store and actions
- [ ] Create API service layer
- [ ] Update Flask backend (add CORS)
- [ ] Style components with Poppins font
- [ ] Test file upload with progress
- [ ] Test document conversion with progress
- [ ] Test search functionality
- [ ] Test document viewing/analysis
- [ ] Build APK
- [ ] Test on Android device
- [ ] Set up Google Play Store deployment

---

## 🔐 Security Considerations

1. **API Authentication**: Add JWT tokens for security
   ```python
   # app.py
   from flask_jwt_extended import JWTManager
   jwt = JWTManager(app)
   ```

2. **File Validation**: Validate file types on backend
3. **Input Sanitization**: Sanitize search queries
4. **Secure Storage**: Use React Native Keychain for tokens
5. **SSL/HTTPS**: Use HTTPS in production

---

## 📊 Performance Optimization

1. **Lazy Loading**: Load documents on-demand
2. **Image Optimization**: Cache document thumbnails
3. **Memory Management**: Unload large files after viewing
4. **Background Tasks**: Use React Native Background Task for conversions
5. **Database**: Replace in-memory storage with SQLite (optional)

---

## 🆘 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Can't connect to backend | Check IP address, ensure device on same network |
| Large file uploads fail | Increase timeout, split into chunks |
| Progress not showing | Use NetworkInfo to detect connection |
| Permissions issue | Add to AndroidManifest.xml |
| Font not loading | Use react-native-custom-fonts |

---

## 📚 Resources

- [React Native Documentation](https://reactnative.dev/)
- [React Navigation](https://reactnavigation.org/)
- [Redux Documentation](https://redux.js.org/)
- [Expo Documentation](https://docs.expo.dev/) (Alternative to React Native CLI)
- [Android Developer Guide](https://developer.android.com/)

---

## 🎓 Expected Timeline

| Phase | Duration |
|-------|----------|
| Setup & Dependencies | 1-2 hours |
| Screen Components | 4-6 hours |
| State Management | 2-3 hours |
| API Integration | 2-3 hours |
| Styling & Theme | 2-3 hours |
| Testing & Debugging | 3-5 hours |
| **Total** | **14-22 hours** |

---

**Your Flask backend is already production-ready for mobile! The only thing left is building the React Native UI.** 🚀
