import React, { useRef } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert, Platform } from 'react-native';
import QRCode from 'react-native-qrcode-svg';
import * as MediaLibrary from 'expo-media-library';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';

export default function ShowQRScreen({ route, navigation }) {
  const { qrData } = route.params;
  const expense = qrData.expense;
  const qrRef = useRef();

  const jsonData = JSON.stringify(qrData);

  const handleDone = () => {
    // Navigate back to home screen
    navigation.reset({
      index: 0,
      routes: [{ name: 'Home' }],
    });
  };

  const saveQRCode = async () => {
    try {
      // Get QR code as data URL
      qrRef.current.toDataURL(async (dataURL) => {
        try {
          // Create file path
          const filename = `KKB_Expense_${expense.title.replace(/\s+/g, '_')}_${Date.now()}.png`;
          const fileUri = FileSystem.documentDirectory + filename;

          // Convert base64 to file
          await FileSystem.writeAsStringAsync(fileUri, dataURL, {
            encoding: FileSystem.EncodingType.Base64,
          });

          // Check if sharing is available
          const isSharingAvailable = await Sharing.isAvailableAsync();

          if (Platform.OS === 'android' || Platform.OS === 'ios') {
            // Request permission to save to media library
            const { status } = await MediaLibrary.requestPermissionsAsync();

            if (status === 'granted') {
              // Save to gallery
              const asset = await MediaLibrary.createAssetAsync(fileUri);
              await MediaLibrary.createAlbumAsync('KKB Expenses', asset, false);

              Alert.alert('Success', 'QR code saved to gallery!');
            } else if (isSharingAvailable) {
              // If permission denied, offer to share instead
              await Sharing.shareAsync(fileUri);
            } else {
              Alert.alert('Permission Denied', 'Cannot save to gallery without permission');
            }
          } else if (isSharingAvailable) {
            // For web or other platforms, use sharing
            await Sharing.shareAsync(fileUri);
          } else {
            Alert.alert('Error', 'Saving/sharing not available on this platform');
          }
        } catch (error) {
          console.error('Error saving QR code:', error);
          Alert.alert('Error', 'Failed to save QR code: ' + error.message);
        }
      });
    } catch (error) {
      console.error('Error generating QR code:', error);
      Alert.alert('Error', 'Failed to generate QR code');
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Expense QR Code</Text>
        <Text style={styles.subtitle}>
          Scan this QR code with the desktop app to import the expense
        </Text>
      </View>

      <View style={styles.qrContainer}>
        <QRCode
          value={jsonData}
          size={300}
          getRef={qrRef}
        />
      </View>

      <TouchableOpacity style={styles.saveButton} onPress={saveQRCode}>
        <Text style={styles.buttonText}>Save QR Code as Image</Text>
      </TouchableOpacity>

      <View style={styles.detailsCard}>
        <Text style={styles.detailsTitle}>Expense Details:</Text>
        <Text style={styles.detailItem}>
          <Text style={styles.detailLabel}>Title: </Text>
          {expense.title}
        </Text>
        <Text style={styles.detailItem}>
          <Text style={styles.detailLabel}>Total Cost: </Text>
          ₱{expense.total_cost.toFixed(2)}
        </Text>

        <Text style={styles.detailSectionTitle}>Paid By:</Text>
        {expense.paid_by.map((payment, index) => (
          <Text key={index} style={styles.detailSubItem}>
            • Amount: ₱{payment.amount.toFixed(2)}
          </Text>
        ))}

        {expense.personal_items.length > 0 && (
          <>
            <Text style={styles.detailSectionTitle}>Personal Items:</Text>
            {expense.personal_items.map((item, index) => (
              <Text key={index} style={styles.detailSubItem}>
                • {item.item_name}: ₱{item.item_cost.toFixed(2)}
              </Text>
            ))}
          </>
        )}
      </View>

      <TouchableOpacity style={styles.doneButton} onPress={handleDone}>
        <Text style={styles.buttonText}>Done</Text>
      </TouchableOpacity>

      <Text style={styles.instruction}>
        Keep this screen open while scanning with the desktop app
      </Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 20,
    backgroundColor: '#f5f5f5',
    alignItems: 'center',
  },
  header: {
    alignItems: 'center',
    marginBottom: 30,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 10,
  },
  subtitle: {
    fontSize: 14,
    color: '#666',
    textAlign: 'center',
    paddingHorizontal: 20,
  },
  qrContainer: {
    backgroundColor: 'white',
    padding: 20,
    borderRadius: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 5,
    marginBottom: 30,
  },
  detailsCard: {
    backgroundColor: 'white',
    padding: 20,
    borderRadius: 10,
    width: '100%',
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  detailsTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 15,
  },
  detailItem: {
    fontSize: 16,
    color: '#555',
    marginBottom: 8,
  },
  detailLabel: {
    fontWeight: 'bold',
    color: '#333',
  },
  detailSectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    marginTop: 15,
    marginBottom: 8,
  },
  detailSubItem: {
    fontSize: 14,
    color: '#666',
    marginLeft: 10,
    marginBottom: 5,
  },
  saveButton: {
    backgroundColor: '#9C27B0',
    padding: 15,
    borderRadius: 8,
    width: '100%',
    alignItems: 'center',
    marginBottom: 15,
  },
  doneButton: {
    backgroundColor: '#4CAF50',
    padding: 15,
    borderRadius: 8,
    width: '100%',
    alignItems: 'center',
    marginBottom: 15,
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  instruction: {
    fontSize: 12,
    color: '#999',
    textAlign: 'center',
    fontStyle: 'italic',
  },
});
