// Guardie Anti Usura — React Native / Expo App
// App.tsx — Root component with navigation

import React, { useEffect } from 'react';
import { StatusBar, Platform } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createStackNavigator } from '@react-navigation/stack';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import * as SplashScreen from 'expo-splash-screen';
import * as Notifications from 'expo-notifications';

// Screens
import HomeScreen from './screens/HomeScreen';
import EmergencyScreen from './screens/EmergencyScreen';
import ReportScreen from './screens/ReportScreen';
import ServicesScreen from './screens/ServicesScreen';
import FAQScreen from './screens/FAQScreen';

// Design tokens
export const COLORS = {
  primary:  '#0a1628',
  accent:   '#d4af37',
  accent2:  '#f0c84e',
  red:      '#cc3300',
  surface:  '#0d1e3a',
  text:     '#e8eaf2',
  muted:    '#8a9ab5',
  border:   'rgba(212,175,55,0.2)',
  glass:    'rgba(13,30,58,0.9)',
};

const Tab = createBottomTabNavigator();

// Notification configuration
Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowAlert: true,
    shouldPlaySound: true,
    shouldSetBadge: true,
  }),
});

SplashScreen.preventAutoHideAsync();

export default function App() {
  useEffect(() => {
    SplashScreen.hideAsync();
    setupNotifications();
  }, []);

  async function setupNotifications() {
    const { status } = await Notifications.requestPermissionsAsync();
    if (status !== 'granted') return;
  }

  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <SafeAreaProvider>
        <NavigationContainer theme={{
          dark: true,
          colors: {
            primary:    COLORS.accent,
            background: COLORS.primary,
            card:       COLORS.surface,
            text:       COLORS.text,
            border:     COLORS.border,
            notification: COLORS.red,
          },
        }}>
          <StatusBar
            barStyle="light-content"
            backgroundColor={COLORS.primary}
            translucent={false}
          />
          <Tab.Navigator
            screenOptions={({ route }) => ({
              tabBarIcon: ({ focused, color, size }) => {
                const icons: Record<string, string> = {
                  Home:      focused ? 'home'       : 'home-outline',
                  Emergenza: focused ? 'call'       : 'call-outline',
                  Denuncia:  focused ? 'document'   : 'document-outline',
                  Servizi:   focused ? 'shield'     : 'shield-outline',
                  FAQ:       focused ? 'help-circle': 'help-circle-outline',
                };
                return <Ionicons name={icons[route.name] as any} size={size} color={color} />;
              },
              tabBarActiveTintColor:   COLORS.accent,
              tabBarInactiveTintColor: COLORS.muted,
              tabBarStyle: {
                backgroundColor:  COLORS.surface,
                borderTopColor:   COLORS.border,
                borderTopWidth:   1,
                height:           Platform.OS === 'android' ? 60 : 80,
                paddingBottom:    Platform.OS === 'android' ? 8 : 20,
              },
              tabBarLabelStyle: { fontSize: 10, fontWeight: '600' },
              headerShown: false,
            })}
          >
            <Tab.Screen name="Home"      component={HomeScreen} />
            <Tab.Screen name="Emergenza" component={EmergencyScreen}
              options={{ tabBarBadge: '!', tabBarBadgeStyle: { backgroundColor: COLORS.red } }} />
            <Tab.Screen name="Denuncia"  component={ReportScreen} />
            <Tab.Screen name="Servizi"   component={ServicesScreen} />
            <Tab.Screen name="FAQ"       component={FAQScreen} />
          </Tab.Navigator>
        </NavigationContainer>
      </SafeAreaProvider>
    </GestureHandlerRootView>
  );
}
