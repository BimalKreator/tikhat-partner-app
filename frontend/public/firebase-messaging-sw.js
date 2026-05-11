importScripts("https://www.gstatic.com/firebasejs/10.12.0/firebase-app-compat.js");
importScripts("https://www.gstatic.com/firebasejs/10.12.0/firebase-messaging-compat.js");

firebase.initializeApp({
    apiKey: "AIzaSyDJpWvbEIoL8ZDgsPkc-mn2ss0JPrH6lxI",
    authDomain: "tikhat-8f84d.firebaseapp.com",
    projectId: "tikhat-8f84d",
    storageBucket: "tikhat-8f84d.firebasestorage.app",
    messagingSenderId: "374010912638",
    appId: "1:374010912638:web:f90309da9d3fc11aba5d2f",
    measurementId: "G-3QCY26Y2CM"
});

const messaging = firebase.messaging();

messaging.onBackgroundMessage(function (payload) {
    const notificationTitle = payload.notification.title;
    const notificationOptions = {
        body: payload.notification.body
    };

    self.registration.showNotification(notificationTitle, notificationOptions);
});
