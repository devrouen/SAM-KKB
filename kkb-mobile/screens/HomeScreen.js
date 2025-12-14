import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  Alert,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function HomeScreen({ navigation }) {
  const [groupData, setGroupData] = useState(null);

  useEffect(() => {
    loadGroupData();
  }, []);

  const loadGroupData = async () => {
    try {
      const data = await AsyncStorage.getItem('groupData');
      if (data) {
        setGroupData(JSON.parse(data));
      }
    } catch (error) {
      console.error('Error loading group data:', error);
    }
  };

  const handleScanQR = () => {
    navigation.navigate('QRScanner', { onScanComplete: handleGroupDataReceived });
  };

  const handleGroupDataReceived = async (data) => {
    try {
      await AsyncStorage.setItem('groupData', JSON.stringify(data));
      setGroupData(data);
      Alert.alert('Success', 'Group data loaded successfully!');
    } catch (error) {
      Alert.alert('Error', 'Failed to save group data');
    }
  };

  const handleAddExpense = () => {
    if (!groupData) {
      Alert.alert('Error', 'Please scan a group QR code first');
      return;
    }
    navigation.navigate('ExpenseForm', { groupData });
  };

  const handleClearGroup = () => {
    Alert.alert(
      'Clear Group',
      'Are you sure you want to clear the current group?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Clear',
          style: 'destructive',
          onPress: async () => {
            await AsyncStorage.removeItem('groupData');
            setGroupData(null);
          },
        },
      ]
    );
  };

  return (
    <View style={styles.container}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Text style={styles.title}>KKB - Smart Expense Splitting</Text>
          <Text style={styles.subtitle}>Mobile App</Text>
        </View>

        {groupData ? (
          <View style={styles.groupCard}>
            <Text style={styles.groupTitle}>{groupData.group_name}</Text>
            <Text style={styles.groupMode}>Mode: {groupData.mode}</Text>
            <Text style={styles.membersTitle}>Members:</Text>
            {groupData.members.map((member, index) => (
              <Text key={index} style={styles.memberItem}>
                • {member.name}
              </Text>
            ))}

            <View style={styles.buttonContainer}>
              <TouchableOpacity
                style={[styles.button, styles.primaryButton]}
                onPress={handleAddExpense}
              >
                <Text style={styles.buttonText}>Add Expense</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={[styles.button, styles.dangerButton]}
                onPress={handleClearGroup}
              >
                <Text style={styles.buttonText}>Clear Group</Text>
              </TouchableOpacity>
            </View>
          </View>
        ) : (
          <View style={styles.noGroupCard}>
            <Text style={styles.noGroupText}>No group loaded</Text>
            <Text style={styles.instructionText}>
              Scan the QR code from your desktop app to import group data
            </Text>
          </View>
        )}

        <TouchableOpacity
          style={[styles.button, styles.scanButton]}
          onPress={handleScanQR}
        >
          <Text style={styles.buttonText}>
            {groupData ? '🔄 Scan New Group' : '📷 Scan Group QR Code'}
          </Text>
        </TouchableOpacity>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  scrollContent: {
    padding: 20,
  },
  header: {
    alignItems: 'center',
    marginBottom: 30,
    paddingVertical: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
    marginTop: 5,
  },
  groupCard: {
    backgroundColor: 'white',
    borderRadius: 10,
    padding: 20,
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  groupTitle: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#4CAF50',
    marginBottom: 10,
  },
  groupMode: {
    fontSize: 16,
    color: '#666',
    marginBottom: 15,
  },
  membersTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 10,
  },
  memberItem: {
    fontSize: 16,
    color: '#555',
    marginLeft: 10,
    marginBottom: 5,
  },
  noGroupCard: {
    backgroundColor: 'white',
    borderRadius: 10,
    padding: 30,
    marginBottom: 20,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  noGroupText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#999',
    marginBottom: 10,
  },
  instructionText: {
    fontSize: 14,
    color: '#666',
    textAlign: 'center',
    lineHeight: 20,
  },
  buttonContainer: {
    marginTop: 20,
  },
  button: {
    padding: 15,
    borderRadius: 8,
    alignItems: 'center',
    marginVertical: 8,
  },
  primaryButton: {
    backgroundColor: '#4CAF50',
  },
  scanButton: {
    backgroundColor: '#2196F3',
  },
  dangerButton: {
    backgroundColor: '#f44336',
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
