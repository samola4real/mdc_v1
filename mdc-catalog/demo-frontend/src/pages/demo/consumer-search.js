import React from 'react';
import MdcV2Consumer from '@/components/mdc/LocalDemoConsumer';
import DemoRoleGuard from '@/components/mdc/DemoRoleGuard';
import { useSelectedDemoRole } from '@/components/mdc/demoAuth';
import { useAuth } from '@/layout/context/AuthContext';

const ConsumerSearch = () => {
    const { authenticated, keycloak, localDemo, demoActor } = useAuth();
    const role = useSelectedDemoRole();
    const searchScope = JSON.stringify([authenticated, role, keycloak?.subject, keycloak?.sessionId]);
    return (
        <div className="mdc-consumer mdc-consumer--local">
            <header className="mdc-consumer-header">
                <h1>Manufacturing Service Discovery</h1>
                <p>
                    Find manufacturing providers that meet your technical requirements. Specify your part type, materials, manufacturing processes and technical specifications to discover eligible manufacturing services.
                </p>
            </header>
            <DemoRoleGuard allowedRoles={['consumer', 'admin']} pageLabel="Consumer or Admin">
                <MdcV2Consumer isolated={localDemo} key={localDemo ? demoActor : searchScope} />
            </DemoRoleGuard>
        </div>
    );
};

export default ConsumerSearch;
