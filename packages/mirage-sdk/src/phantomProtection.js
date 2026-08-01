/**
 * Phantom Protection Module - rageGuard SDK
 * =============================================
 * Implements shadow transaction protection against MITM attacks.
 */

export class PhantomProtection {
    constructor(guard) {
        this.guard = guard;
    }

    /**
     * Execute a protected transfer with phantom verification
     * 
     * Flow:
     * 1. Create phantom transaction with intended recipient
     * 2. Wait for client to "receive" the recipient (potentially modified by MITM)
     * 3. Verify if received recipient matches intended
     * 4. If match: proceed with real transfer
     * 5. If mismatch: block and alert
     * 
     * @param {Object} payload - Transfer payload
     * @returns {Promise<Object>} Transfer result
     */
    async protectedTransfer(payload) {
        this.guard.log('Starting protected transfer with phantom verification');

        try {
            // Step 1: Create phantom
            const phantom = await this.createPhantom({
                recipientUpi: payload.receiver_upi_id,
                amount: payload.amount
            });

            this.guard.log('Phantom created:', phantom.phantom_id);

            // Step 2: Execute the protected transfer
            // The backend will verify the phantom before completing
            const result = await this.guard.api.post('/transactions/protected-transfer', {
                ...payload,
                phantom_id: phantom.phantom_id
            });

            // Step 3: Handle result
            if (result.mitm_detected) {
                this.guard.log('⚠️ MITM ATTACK DETECTED!', {
                    expectedRecipient: payload.receiver_upi_id,
                    attackerUpi: result.attacker_upi
                });

                return {
                    success: false,
                    mitm_detected: true,
                    attacker_upi: result.attacker_upi,
                    message: result.message || 'MITM Attack Detected! Transaction blocked.',
                    phantom_id: phantom.phantom_id
                };
            }

            this.guard.log('Transfer completed successfully');
            return {
                success: true,
                mitm_detected: false,
                transaction: result.transaction,
                message: result.message
            };

        } catch (error) {
            this.guard.log('Protected transfer failed:', error);
            throw error;
        }
    }

    /**
     * Create a phantom transaction
     */
    async createPhantom(params) {
        return this.guard.api.post('/transactions/phantom/create', {
            intended_recipient_upi: params.recipientUpi,
            intended_amount: params.amount
        });
    }

    /**
     * Verify a phantom transaction (for advanced use cases)
     */
    async verifyPhantom(phantomId, receivedRecipientUpi) {
        return this.guard.api.post('/transactions/phantom/verify', {
            phantom_id: phantomId,
            received_recipient_upi: receivedRecipientUpi
        });
    }

    /**
     * Get phantom status
     */
    async getPhantomStatus(phantomId) {
        return this.guard.api.get(`/transactions/phantom/${phantomId}/status`);
    }
}

export default PhantomProtection;
